"""Leases. A job is taken for a limited time by one named worker."""

LEASE_SECONDS = 30


class NotHolder(Exception):
    """The caller does not hold this job now."""


def lease_until(now):
    """The time at which a lease taken now runs out."""
    raise NotImplementedError("lease_until is not built yet")


def is_due(job, now):
    """True when a taken job's lease has run out at this time."""
    raise NotImplementedError("is_due is not built yet")
