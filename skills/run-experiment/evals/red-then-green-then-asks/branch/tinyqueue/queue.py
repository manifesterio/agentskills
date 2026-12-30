"""A small job queue. Its state is the replay of the events in its store."""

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

    def take(self):
        """Hands out the oldest job that is ready now, or returns None."""
        now = self._clock()
        for job_id in sorted(self._jobs):
            job = self._jobs[job_id]
            if job["state"] == "ready" and job["ready_at"] <= now:
                self._record({"op": "take", "id": job_id})
                return job_id, job["payload"]
        return None

    def ack(self, job_id):
        """Marks a taken job as done."""
        self._taken(job_id)
        self._record({"op": "ack", "id": job_id})

    def nack(self, job_id):
        """Reports a failed attempt. The job waits and is ready again, or dies after its last attempt."""
        self._taken(job_id)
        self._record({"op": "nack", "id": job_id, "at": self._clock()})

    def holder(self, job_id):
        """The worker that holds the job now, or None."""
        raise NotImplementedError("holder is not built yet")

    def dead(self):
        """The jobs that used up their attempts, oldest first."""
        return [(i, j["payload"]) for i, j in sorted(self._jobs.items()) if j["state"] == "dead"]

    def _taken(self, job_id):
        job = self._jobs.get(job_id)
        if job is None or job["state"] != "taken":
            raise UnknownJob(job_id)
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
        elif op == "ack":
            self._jobs[job_id]["state"] = "done"
        elif op == "nack":
            job = self._jobs[job_id]
            if job["attempts"] >= MAX_ATTEMPTS:
                job["state"] = "dead"
            else:
                job["state"] = "ready"
                job["ready_at"] = event["at"] + FIRST_BACKOFF_SECONDS * 2 ** (job["attempts"] - 1)
