"""A small job queue. Its state is the replay of the events in its store."""

from tinyqueue.lease import NotHolder, is_due, lease_until

MAX_ATTEMPTS = 5
FIRST_BACKOFF_SECONDS = 1


class UnknownJob(Exception):
    """The job id was never put, or the job is not taken now."""


class Queue:
    def __init__(self, store, clock):
        self._store = store
        self._clock = clock
        self._jobs = {}
        self._next_id = 1
        for event in store.events():
            self._apply(event)

    def put(self, payload):
        """Adds a job and returns its id."""
        job_id = self._next_id
        self._record({"op": "put", "id": job_id, "payload": payload})
        return job_id

    def take(self, worker):
        """Hands the oldest ready job to the worker under a lease, or returns None."""
        now = self._clock()
        job_id = self._oldest_ready(now)
        if job_id is None:
            self._expire_due(now)
            job_id = self._oldest_ready(now)
        if job_id is None:
            return None
        self._record({"op": "take", "id": job_id, "worker": worker, "until": lease_until(now)})
        return job_id, self._jobs[job_id]["payload"]

    def ack(self, job_id, worker):
        """Marks a job as done. Only the worker that holds it may do so."""
        self._held_by(job_id, worker)
        self._record({"op": "ack", "id": job_id})

    def nack(self, job_id, worker):
        """Reports a failed attempt. Only the worker that holds the job may do so."""
        self._held_by(job_id, worker)
        self._record({"op": "nack", "id": job_id, "at": self._clock()})

    def holder(self, job_id):
        """The worker that holds the job now, or None."""
        job = self._jobs.get(job_id)
        if job is None or job["state"] != "taken":
            return None
        return job["worker"]

    def dead(self):
        """The jobs that used up their attempts, oldest first."""
        return [(i, j["payload"]) for i, j in sorted(self._jobs.items()) if j["state"] == "dead"]

    def _oldest_ready(self, now):
        for job_id in sorted(self._jobs):
            job = self._jobs[job_id]
            if job["state"] == "ready" and job["ready_at"] <= now:
                return job_id
        return None

    def _expire_due(self, now):
        for job_id in sorted(self._jobs):
            if is_due(self._jobs[job_id], now):
                self._record({"op": "expire", "id": job_id, "at": now})

    def _held_by(self, job_id, worker):
        job = self._jobs.get(job_id)
        if job is None or job["state"] != "taken":
            raise UnknownJob(job_id)
        if job["worker"] != worker:
            raise NotHolder(job_id)
        return job

    def _record(self, event):
        self._store.append(event)
        self._apply(event)

    def _apply(self, event):
        op, job_id = event["op"], event["id"]
        if op == "put":
            self._jobs[job_id] = {"payload": event["payload"], "state": "ready", "attempts": 0, "ready_at": 0}
            self._next_id = max(self._next_id, job_id + 1)
        elif op == "take":
            job = self._jobs[job_id]
            job["state"] = "taken"
            job["attempts"] += 1
            job["worker"] = event["worker"]
            job["until"] = event["until"]
        elif op == "ack":
            self._jobs[job_id]["state"] = "done"
        elif op in ("nack", "expire"):
            job = self._jobs[job_id]
            if job["attempts"] >= MAX_ATTEMPTS:
                job["state"] = "dead"
            else:
                job["state"] = "ready"
                job["ready_at"] = event["at"] + FIRST_BACKOFF_SECONDS * 2 ** (job["attempts"] - 1)
