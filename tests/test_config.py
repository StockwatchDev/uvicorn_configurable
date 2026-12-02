"config tests"

import inspect
from typing import Any

import pytest
import uvicorn
from application_settings import ValidationError

from uvicorn_configurable import UvicornConfigSection
from uvicorn_configurable.config import (
    UvicornApplicationConfigSection,
    UvicornDevelopmentConfigSection,
    UvicornHTTPConfigSection,
    UvicornHTTPSConfigSection,
    UvicornImplementationConfigSection,
    UvicornLoggingConfigSection,
    UvicornProductionConfigSection,
    UvicornResourceLimitsConfigSection,
    UvicornSocketBindingConfigSection,
    UvicornTimeoutsConfigSection,
)

UVICORN_PARAMETERS = inspect.signature(uvicorn.run).parameters


def test_defaults_agree_with_uvicorn() -> None:
    """
    Every emitted key is accepted by uvicorn and has the uvicorn default
    """
    config = UvicornConfigSection().as_uvicorn_config_dict()
    assert not set(config) - set(UVICORN_PARAMETERS)
    # None in newer uvicorn versions, which h11 treats as 16 KiB
    assert config.pop("h11_max_incomplete_event_size") in (
        16384,
        UVICORN_PARAMETERS["h11_max_incomplete_event_size"].default,
    )
    # older uvicorn versions default to the weak "TLSv1" list, which we override
    assert config.pop("ssl_ciphers") is None
    assert config == {key: UVICORN_PARAMETERS[key].default for key in config}


def test_all_set_values_are_emitted() -> None:
    """
    Values that are set end up in the dictionary, under keys that uvicorn accepts
    """
    config = UvicornConfigSection(
        application=UvicornApplicationConfigSection(app="main:app"),
        socket_binding=UvicornSocketBindingConfigSection(uds="/tmp/uvicorn.sock", fd=0),
        development=UvicornDevelopmentConfigSection(reload_dirs=["src"]),
        production=UvicornProductionConfigSection(workers=4),
        logging=UvicornLoggingConfigSection(set_default_log_config=False, log_config="log.json", log_level="debug"),
        http=UvicornHTTPConfigSection(set_default_forwarded_allow_ips=False, forwarded_allow_ips=["10.0.0.1"]),
        https=UvicornHTTPSConfigSection(
            ssl_keyfile="key.pem",
            ssl_keyfile_password="secret",
            ssl_certfile="cert.pem",
            ssl_ca_certs="ca.pem",
            ssl_ciphers="ECDHE+AESGCM",
        ),
        resource_limits=UvicornResourceLimitsConfigSection(limit_concurrency=0, limit_max_requests=10),
        timeouts=UvicornTimeoutsConfigSection(timeout_graceful_shutdown=0),
    ).as_uvicorn_config_dict()
    assert not set(config) - set(UVICORN_PARAMETERS)
    expected: dict[str, Any] = {
        "app": "main:app",
        "uds": "/tmp/uvicorn.sock",
        "fd": 0,
        "reload_dirs": ["src"],
        "workers": 4,
        "log_config": "log.json",
        "log_level": "debug",
        "forwarded_allow_ips": ["10.0.0.1"],
        "ssl_keyfile": "key.pem",
        "ssl_keyfile_password": "secret",
        "ssl_certfile": "cert.pem",
        "ssl_ca_certs": "ca.pem",
        "ssl_ciphers": "ECDHE+AESGCM",
        "limit_concurrency": 0,
        "limit_max_requests": 10,
        "timeout_graceful_shutdown": 0,
    }
    assert {key: config[key] for key in expected} == expected


@pytest.mark.parametrize("value", [-1, -5])
def test_negative_values_are_not_set(value: int) -> None:
    """
    Any negative value means not set
    """
    config = UvicornConfigSection(
        socket_binding=UvicornSocketBindingConfigSection(fd=value),
        resource_limits=UvicornResourceLimitsConfigSection(limit_concurrency=value, limit_max_requests=value),
        timeouts=UvicornTimeoutsConfigSection(timeout_graceful_shutdown=value),
    ).as_uvicorn_config_dict()
    assert not {"fd", "limit_concurrency", "limit_max_requests", "timeout_graceful_shutdown"} & set(config)


@pytest.mark.parametrize(("value", "expected"), [(0, False), (1, True)])
def test_use_colors(value: int, expected: bool) -> None:
    """
    use_colors is converted to a bool
    """
    assert UvicornLoggingConfigSection(use_colors=value).as_uvicorn_config_dict()["use_colors"] is expected


def test_no_log_config() -> None:
    """
    An empty log_config disables the uvicorn default log configuration
    """
    assert UvicornLoggingConfigSection(set_default_log_config=False).as_uvicorn_config_dict()["log_config"] is None


@pytest.mark.parametrize(
    ("section", "data"),
    [
        (UvicornSocketBindingConfigSection, {"port": 65536}),
        (UvicornSocketBindingConfigSection, {"port": -1}),
        (UvicornProductionConfigSection, {"workers": -1}),
        (UvicornLoggingConfigSection, {"log_level": "nonsense"}),
        (UvicornLoggingConfigSection, {"use_colors": 5}),
        (UvicornImplementationConfigSection, {"loop": "foo"}),
        (UvicornImplementationConfigSection, {"http": "h2"}),
        (UvicornImplementationConfigSection, {"ws": "foo"}),
        (UvicornImplementationConfigSection, {"lifespan": "yes"}),
        (UvicornImplementationConfigSection, {"ws_ping_timeout": -1.0}),
        (UvicornImplementationConfigSection, {"h11_max_incomplete_event_size": 0}),
        (UvicornHTTPSConfigSection, {"ssl_cert_reqs": 3}),
        (UvicornResourceLimitsConfigSection, {"backlog": -1}),
        (UvicornTimeoutsConfigSection, {"timeout_keep_alive": -1}),
    ],
)
def test_invalid_values_are_rejected(section: type[Any], data: dict[str, Any]) -> None:
    """
    Invalid values are rejected when loading
    """
    with pytest.raises(ValidationError):
        section.set(data)


@pytest.mark.parametrize(
    ("section", "data"),
    [
        (UvicornSocketBindingConfigSection, {"port": 0}),
        (UvicornLoggingConfigSection, {"log_level": "INFO"}),
        (UvicornImplementationConfigSection, {"loop": "my.module:factory"}),
        (UvicornImplementationConfigSection, {"ws": "websockets-sansio"}),
        (UvicornHTTPSConfigSection, {"ssl_cert_reqs": 2}),
    ],
)
def test_valid_values_are_accepted(section: type[Any], data: dict[str, Any]) -> None:
    """
    Values that uvicorn accepts are kept as they are
    """
    config = section.set(data).as_uvicorn_config_dict()
    assert {key: config[key] for key in data} == data


def test_ignored_forwarded_allow_ips_is_rejected() -> None:
    """
    A list that would be ignored is an error
    """
    with pytest.raises(ValidationError, match="set_default_forwarded_allow_ips = false"):
        UvicornHTTPConfigSection.set({"forwarded_allow_ips": ["10.0.0.1"]})
