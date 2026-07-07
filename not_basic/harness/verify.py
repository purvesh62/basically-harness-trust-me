"""Verify — ask the environment whether the work is real. Never trust the transcript."""


def check(spec, result: dict, backend) -> tuple[bool, str]:
    if spec.verify is None:
        return True, "(no verifier declared)"
    return spec.verify(result, backend)
