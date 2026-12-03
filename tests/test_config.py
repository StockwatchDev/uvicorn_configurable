"config tests"

import inspect
from typing import Any

import pytest
import uvicorn
from application_settings import ValidationError

from uvicorn_configurable import (
    UvicornApplicationConfigSection,
    UvicornConfigSection,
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
        application=UvicornApplicationConfigSection(app="main:app", app_dir="src"),
        socket_binding=UvicornSocketBindingConfigSection(uds="/tmp/uvicorn.sock", fd=0),
        development=UvicornDevelopmentConfigSection(
            reload_dirs=["src"], reload_includes=["*.toml"], reload_excludes=["*.log"], reload_delay=1.0
        ),
        production=UvicornProductionConfigSection(workers=4, env_file=".env"),
        implementation=UvicornImplementationConfigSection(ws_per_message_deflate=False),
        logging=UvicornLoggingConfigSection(set_default_log_config=False, log_config="log.json", log_level="debug"),
        http=UvicornHTTPConfigSection(
            set_default_forwarded_allow_ips=False, forwarded_allow_ips=["10.0.0.1"], headers=[("x-test", "yes")]
        ),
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
        "reload_includes": ["*.toml"],
        "reload_excludes": ["*.log"],
        "reload_delay": 1.0,
        "app_dir": "src",
        "env_file": ".env",
        "ws_per_message_deflate": False,
        "headers": [("x-test", "yes")],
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


@pytest.mark.parametrize(
    ("section", "key", "value"),
    [
        (UvicornProductionConfigSection, "timeout_worker_healthcheck", 10),
        (UvicornImplementationConfigSection, "http2", True),
        (UvicornImplementationConfigSection, "reset_contextvars", True),
        (UvicornResourceLimitsConfigSection, "limit_max_requests_jitter", 3),
    ],
)
def test_newer_options_are_emitted_only_when_set(section: type[Any], key: str, value: int) -> None:
    """
    Options that older uvicorn versions lack are left out unless set
    """
    assert key not in section().as_uvicorn_config_dict()
    assert section.set({key: value}).as_uvicorn_config_dict()[key] == value
    if key in UVICORN_PARAMETERS:
        assert getattr(section(), key) == UVICORN_PARAMETERS[key].default


def test_headers_from_arrays() -> None:
    """
    TOML arrays are accepted as header pairs
    """
    config = UvicornHTTPConfigSection.set({"headers": [["x-test", "yes"]]}).as_uvicorn_config_dict()
    assert config["headers"] == [("x-test", "yes")]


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


def test_ignored_log_config_is_rejected() -> None:
    """
    A log_config that would be ignored is an error
    """
    with pytest.raises(ValidationError, match="set_default_log_config = false"):
        UvicornLoggingConfigSection.set({"log_config": "log.json"})


@pytest.mark.parametrize("log_config", ["", "log.json"])
@pytest.mark.parametrize("use_colors", [0, 1])
def test_ignored_use_colors_is_rejected(log_config: str, use_colors: int) -> None:
    """
    use_colors without the default log configuration would be ignored and is an error
    """
    data = {"set_default_log_config": False, "log_config": log_config, "use_colors": use_colors}
    with pytest.raises(ValidationError, match="use_colors requires set_default_log_config = true"):
        UvicornLoggingConfigSection.set(data)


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
