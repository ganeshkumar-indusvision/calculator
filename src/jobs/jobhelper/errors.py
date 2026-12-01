"""Job errors."""


def _make_error(name: str, base: type[Exception], builder):
    """Create an Exception subclass from a message/attribute builder."""
    def __init__(self, *args, **kwargs) -> None:
        msg, attrs = builder(*args, **kwargs)
        for key, value in attrs.items():
            setattr(self, key, value)
        base.__init__(self, msg)

    return type(name, (base,), {"__init__": __init__})


JobNotFoundError = _make_error(
    "JobNotFoundError",
    LookupError,
    lambda job_id: (f"No job with id {job_id}", {"job_id": job_id}),
)
InvalidJobError = _make_error(
    "InvalidJobError",
    ValueError,
    lambda op, reason: (reason, {"op": op, "reason": reason}),
)

_ERROR_MAP = {
    "not_found": JobNotFoundError,
    "invalid": InvalidJobError,
}


def raise_job_error(tag: str, *args, **kwargs) -> None:
    """Raise a job error by tag ('not_found' or 'invalid').
    Input: `tag` error key plus positional/keyword arguments for that error.
    Output: raises the matching exception; never returns.
    """
    err_cls = _ERROR_MAP.get(tag)
    if err_cls is None:
        raise ValueError(f"Unknown error tag: {tag!r}")
    raise err_cls(*args, **kwargs)
