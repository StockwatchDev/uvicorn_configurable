"tests for running uvicorn with only a config file"

import socket
import subprocess
import sys
import time
from pathlib import Path
from typing import Any
from urllib.request import urlopen

import pytest
import uvicorn

from uvicorn_configurable import run_uvicorn_from_cli

APP = """
async def app(scope, receive, send):
    await send({"type": "http.response.start", "status": 200, "headers": []})
    await send({"type": "http.response.body", "body": b"served"})
"""


def write_config(folder: Path, text: str) -> str:
    """
    Write a config file and return its path
    """
    path = folder / "config.toml"
    path.write_text(text, encoding="utf-8")
    return str(path)


def test_run_with_config_file(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """
    The settings from the file are passed to uvicorn, also when called a second time
    """
    calls: list[dict[str, Any]] = []
    monkeypatch.setattr(uvicorn, "run", lambda **kwargs: calls.append(kwargs))
    for port in (1234, 4321):
        text = f'[uvicorn_config.application]\napp = "main:app"\n[uvicorn_config.socket_binding]\nport = {port}\n'
        monkeypatch.setattr(sys, "argv", ["x", "-c", write_config(tmp_path, text)])
        run_uvicorn_from_cli()
    assert [(call["app"], call["port"]) for call in calls] == [("main:app", 1234), ("main:app", 4321)]


def test_missing_app(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """
    A config without app gives a clear message
    """
    text = "[uvicorn_config.socket_binding]\nport = 1234\n"
    monkeypatch.setattr(sys, "argv", ["x", "-c", write_config(tmp_path, text)])
    with pytest.raises(SystemExit, match="no app to serve"):
        run_uvicorn_from_cli()


def test_uvicorn_not_installed(monkeypatch: pytest.MonkeyPatch) -> None:
    """
    Without uvicorn the message says what to install
    """
    monkeypatch.setitem(sys.modules, "uvicorn", None)
    with pytest.raises(SystemExit, match="uvicorn is not installed"):
        run_uvicorn_from_cli()


def test_python_m(tmp_path: Path) -> None:
    """
    'python -m uvicorn_configurable' serves an app from the working directory
    """
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    (tmp_path / "main.py").write_text(APP, encoding="utf-8")
    text = f'[uvicorn_config.application]\napp = "main:app"\n[uvicorn_config.socket_binding]\nport = {port}\n'
    command = [sys.executable, "-m", "uvicorn_configurable", "-c", write_config(tmp_path, text)]
    with subprocess.Popen(command, cwd=tmp_path) as process:
        try:
            deadline = time.monotonic() + 30
            while True:
                try:
                    with urlopen(f"http://127.0.0.1:{port}", timeout=5) as response:
                        assert response.read() == b"served"
                    break
                except OSError:
                    assert process.poll() is None and time.monotonic() < deadline, "the server did not answer"
                    time.sleep(0.2)
        finally:
            process.kill()
