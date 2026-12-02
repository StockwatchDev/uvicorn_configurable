# uvicorn_configurable - version develop (to become 0.2.0) #

[![pypi](https://img.shields.io/pypi/v/uvicorn_configurable.svg)](https://pypi.python.org/pypi/uvicorn_configurable)
[![versions](https://img.shields.io/pypi/pyversions/uvicorn_configurable.svg)](https://github.com/StockwatchDev/uvicorn_configurable)
<!-- [![Build Status](https://github.com/StockwatchDev/application_settings/actions/workflows/merge_checks.yml/badge.svg?branch=develop)](https://github.com/StockwatchDev/application_settings/actions) -->
<!-- [![codecov](https://codecov.io/gh/StockwatchDev/application_settings/branch/develop/graph/badge.svg)](https://app.codecov.io/gh/StockwatchDev/application_settings) -->
[![Checked with mypy](http://www.mypy-lang.org/static/mypy_badge.svg)](http://mypy-lang.org/)
[![linting: pylint](https://img.shields.io/badge/linting-pylint-yellowgreen)](https://github.com/PyCQA/pylint)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Imports: isort](https://img.shields.io/badge/%20imports-isort-%231674b1?style=flat&labelColor=ef8336)](https://pycqa.github.io/isort/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Facilitates file-based configuration for [`uvicorn`](https://github.com/encode/uvicorn), a Python ASGI web server,
through the use of an [`application_settings`](https://github.com/StockwatchDev/application_settings) ConfigSection.

## Installation ##

Install the package with the `uvicorn` extra, which brings `uvicorn` 0.30 or newer:

```console
python -m pip install "uvicorn_configurable[uvicorn]"
```

## Usage ##

Add a `UvicornConfigSection` to your config and pass it on to `uvicorn`:

```python
import uvicorn
from application_settings import ConfigBase, config_filepath_from_cli, dataclass

from uvicorn_configurable import UvicornConfigSection


@dataclass(frozen=True)
class ExampleConfig(ConfigBase):
    """Config for the application."""

    uvicorn_config: UvicornConfigSection = UvicornConfigSection()


config_filepath_from_cli(ExampleConfig, load=True)
uvicorn.run(**ExampleConfig.get().uvicorn_config.as_uvicorn_config_dict())
```

With a `config.toml` such as:

```toml
[uvicorn_config.application]
app = "my_module:app"

[uvicorn_config.socket_binding]
port = 6543
```

run your script with `-c config.toml`. See the
[documentation](https://stockwatchdev.github.io/uvicorn_configurable/develop/) for all options.

## License ##

This project is licensed under the terms of the MIT license.
