"""Module that defines a Config for an application that uses uvicorn-configurable and no other application settings"""

from argparse import ArgumentParser

from application_settings import ConfigBase, attributes_doc, config_filepath_from_cli, dataclass

from uvicorn_configurable.config import UvicornConfigSection


@attributes_doc
@dataclass(frozen=True)
class UvicornStandaloneConfig(ConfigBase):
    """Utility config class for applications that only use uvicorn-configurable and no other application-settings"""

    uvicorn_config: UvicornConfigSection = UvicornConfigSection()
    """The uvicorn configuration section."""


def run_uvicorn_from_cli() -> None:
    """Run uvicorn with the settings from the config file that is passed on the command line with '-c'."""
    try:
        import uvicorn  # pylint: disable=import-outside-toplevel  # it is an optional dependency
    except ImportError as error:
        raise SystemExit('uvicorn is not installed; install "uvicorn_configurable[uvicorn]"') from error

    # a parser of our own: the default one of application_settings is shared, so '-c' can be added to it only once
    config_filepath_from_cli(UvicornStandaloneConfig, parser=ArgumentParser(), load=True)
    section = UvicornStandaloneConfig.get().uvicorn_config
    if not section.application.app:
        raise SystemExit("no app to serve: set 'app' in [uvicorn_config.application] and pass the config file with -c")
    uvicorn.run(**section.as_uvicorn_config_dict())
