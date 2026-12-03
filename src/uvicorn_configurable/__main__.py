"""Run uvicorn as configured in a file: 'python -m uvicorn_configurable -c config.toml'."""

from uvicorn_configurable.uvicorn_application_config import run_uvicorn_from_cli

if __name__ == "__main__":
    run_uvicorn_from_cli()
