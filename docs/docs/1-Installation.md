# Install the package #

`uvicorn_configurable` is available for [pypi](https://pypi.org/project/uvicorn_configurable/)
and can hence be installed with [pip](https://pypi.org/project/pip) or
[poetry](https://python-poetry.org). The package is not available on
[conda](https://docs.conda.io/en/latest/).

If you don't want to wait for a release and prefer to try the develop version, then you
can install from our repo.

=== "Windows"
    ```python
    # From pypi with pip:
    py -m pip install -U "uvicorn_configurable[uvicorn]"

    # From pypi with poetry:
    poetry add "uvicorn_configurable[uvicorn]"

    # From the repo with pip:
    py -m pip install "uvicorn_configurable[uvicorn] @ git+https://github.com/StockwatchDev/uvicorn_configurable@develop"

    # From the repo with poetry:
    poetry add git+https://github.com/StockwatchDev/uvicorn_configurable#develop --extras uvicorn
    ```

=== "Linux"
    ```python
    # From pypi with pip:
    python -m pip install -U "uvicorn_configurable[uvicorn]"

    # From pypi with poetry:
    poetry add "uvicorn_configurable[uvicorn]"

    # From the repo with pip:
    python -m pip install "uvicorn_configurable[uvicorn] @ git+https://github.com/StockwatchDev/uvicorn_configurable@develop"

    # From the repo with poetry:
    poetry add git+https://github.com/StockwatchDev/uvicorn_configurable#develop --extras uvicorn
    ```

The `uvicorn` extra installs `uvicorn` 0.30 or newer along with the package. Leave the extra out if your project
already depends on `uvicorn`.

We have direct dependencies on the following package(s):

- [application_settings](https://pypi.org/project/application_settings/)
- [pydantic](https://pypi.org/project/pydantic/)
