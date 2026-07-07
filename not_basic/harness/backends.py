"""Backends — WHERE the agent's files and shell live. The harness owns the environment.

make_backend(kind) -> (backend, cleanup):
    "state"        ephemeral, files in graph state (safe default)
    "local:<dir>"  real disk + real shell, jailed under <dir>
    "daytona"      disposable cloud VM — full autonomy, blast radius = the VM
"""

from deepagents.backends import LocalShellBackend, StateBackend
from deepagents.backends.protocol import (
    ExecuteResponse,
    FileDownloadResponse,
    FileUploadResponse,
)
from deepagents.backends.sandbox import BaseSandbox


class DaytonaBackend(BaseSandbox):
    """All file tools + execute run inside a Daytona sandbox (lesson 22 pattern)."""

    def __init__(self, sandbox, default_timeout: int = 120) -> None:
        self._sandbox = sandbox
        self._default_timeout = default_timeout

    @property
    def id(self) -> str:
        return self._sandbox.id

    def execute(self, command: str, *, timeout: int | None = None) -> ExecuteResponse:
        r = self._sandbox.process.exec(command, timeout=timeout or self._default_timeout)
        return ExecuteResponse(output=r.result, exit_code=r.exit_code)

    def upload_files(self, files: list[tuple[str, bytes]]) -> list[FileUploadResponse]:
        out = []
        for path, content in files:
            try:
                self._sandbox.fs.upload_file(content, path)
                out.append(FileUploadResponse(path=path))
            except Exception as e:  # partial-success contract
                out.append(FileUploadResponse(path=path, error=str(e)))
        return out

    def download_files(self, paths: list[str]) -> list[FileDownloadResponse]:
        out = []
        for path in paths:
            try:
                out.append(FileDownloadResponse(path=path, content=self._sandbox.fs.download_file(path)))
            except Exception:
                out.append(FileDownloadResponse(path=path, error="file_not_found"))
        return out


def make_backend(kind: str):
    if kind == "state":
        return StateBackend(), lambda: None
    if kind.startswith("local:"):
        root = kind.split(":", 1)[1]
        return (LocalShellBackend(root_dir=root, virtual_mode=True, inherit_env=False, timeout=30),
                lambda: None)
    if kind == "daytona":
        from daytona import CreateSandboxBaseParams, Daytona

        d = Daytona()
        sb = d.create(CreateSandboxBaseParams(language="python", labels={"harness": "demo"},
                                              auto_stop_interval=1))
        print(f"[harness] daytona sandbox up: {sb.id}")
        return DaytonaBackend(sb), lambda: (d.delete(sb), print("[harness] sandbox deleted"))
    raise ValueError(f"unknown backend kind: {kind!r}")
