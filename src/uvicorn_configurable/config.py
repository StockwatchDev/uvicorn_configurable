"""Module that defines a ConfigSection for uvicorn"""

from __future__ import annotations

import ssl
from dataclasses import asdict, field
from typing import Annotated, Any, Literal

from application_settings import ConfigSectionBase, attributes_doc, dataclass
from pydantic import Field

# Next to the names that uvicorn knows (which ones depends on its version), it accepts '<module>:<attribute>' strings
_IMPORT_STRING = r"[\w.]+:[\w.]+"
_Loop = Annotated[str, Field(pattern=rf"^(auto|none|asyncio|uvloop|zuvloop|{_IMPORT_STRING})$")]
_Http = Annotated[str, Field(pattern=rf"^(auto|h11|httptools|zttp|{_IMPORT_STRING})$")]
_Ws = Annotated[str, Field(pattern=rf"^(auto|none|websockets|websockets-sansio|wsproto|{_IMPORT_STRING})$")]
# uvicorn treats log levels case-insensitively
_LogLevel = Annotated[str, Field(pattern=r"^(?i:critical|error|warning|info|debug|trace)?$")]
_NonNegativeInt = Annotated[int, Field(ge=0)]
_NonNegativeFloat = Annotated[float, Field(ge=0)]


def _pop_unset(uvicorn_config_dict: dict[str, Any], **unset_values: Any) -> None:
    """Remove the items that have their 'not set' value, so that uvicorn versions without them keep working."""
    for key, unset_value in unset_values.items():
        if uvicorn_config_dict[key] == unset_value:
            del uvicorn_config_dict[key]


@attributes_doc
@dataclass(frozen=True)
class UvicornApplicationConfigSection(ConfigSectionBase):
    """ConfigSection for uvicorn, settings related to the application to serve."""

    app: str = ""
    """The ASGI application to run, in the format `'<module>:<attribute>'`. Set to '' if you supply the app instance.
    Default: ''."""

    factory: bool = False
    """Whether or not to treat app as an application factory, i.e. a () -> <ASGI app> callable; default: False."""

    app_dir: str = ""
    """Directory to add to sys.path, to look for the app in. Only supported by uvicorn.run, not by uvicorn.Config.
    Set to '' if you don't want to use this. Default: ''."""

    def as_uvicorn_config_dict(self) -> dict[str, Any]:
        """Converts UvicornApplicationConfigSection to a dictionary suitable for Uvicorn configuration."""
        uvicorn_config_dict = asdict(self)
        _pop_unset(uvicorn_config_dict, app="", app_dir="")
        return uvicorn_config_dict


@attributes_doc
@dataclass(frozen=True)
class UvicornSocketBindingConfigSection(ConfigSectionBase):
    """ConfigSection for uvicorn, settings related to socket binding."""

    host: str = "127.0.0.1"
    """Bind socket to this host. Use '0.0.0.0' to make the application available on your local network.
    IPv6 addresses are supported, for example: '::'. Default: '127.0.0.1'."""

    port: Annotated[int, Field(ge=0, le=65535)] = 8000
    """Bind to a socket with this port. Default: 8000"""

    uds: str = ""
    """Bind to a UNIX domain socket, for example '/tmp/uvicorn.sock'. Useful if you want to run Uvicorn behind a
    reverse proxy. Set to '' if you don't want to use this. Default: ''."""

    fd: int = -1
    """Bind to socket from this file descriptor. Useful if you want to run Uvicorn within a process manager.
    Set to a negative number if you don't want to use this. Default: -1."""

    def as_uvicorn_config_dict(self) -> dict[str, Any]:
        """Converts UvicornSocketBindingConfigSection to a dictionary suitable for Uvicorn configuration."""
        uvicorn_config_dict = asdict(self)
        if not self.uds:
            uvicorn_config_dict.pop("uds")
        if self.fd < 0:
            uvicorn_config_dict.pop("fd")
        return uvicorn_config_dict


@attributes_doc
@dataclass(frozen=True)
class UvicornDevelopmentConfigSection(ConfigSectionBase):
    """ConfigSection for uvicorn, settings related to development."""

    reload: bool = False
    """Whether or not to enable auto-reload, which requires 'app' to be set and makes uvicorn ignore 'workers'.
    Default: False."""

    reload_dirs: list[str] = field(default_factory=lambda: [])
    """Specify which directories to watch for python file changes. If an empty list, then by default the whole current
    directory will be watched. Default: []."""

    reload_includes: list[str] = field(default_factory=lambda: [])
    """Glob patterns of files to watch in addition to the python files. Requires the watchfiles package, which is part
    of the uvicorn [standard] optional extras. Default: []."""

    reload_excludes: list[str] = field(default_factory=lambda: [])
    """Glob patterns of files not to watch. Requires the watchfiles package, which is part of the uvicorn [standard]
    optional extras. Default: []."""

    reload_delay: _NonNegativeFloat = 0.25
    """Delay, in seconds, between checks whether the app needs to be reloaded. Default: 0.25."""

    def as_uvicorn_config_dict(self) -> dict[str, Any]:
        """Converts UvicornDevelopmentConfigSection to a dictionary suitable for Uvicorn configuration."""
        uvicorn_config_dict = asdict(self)
        _pop_unset(uvicorn_config_dict, reload_dirs=[], reload_includes=[], reload_excludes=[], reload_delay=0.25)
        return uvicorn_config_dict


@attributes_doc
@dataclass(frozen=True)
class UvicornProductionConfigSection(ConfigSectionBase):
    """ConfigSection for uvicorn, settings related to production."""

    workers: _NonNegativeInt = 0
    """Use multiple worker processes. Set to 0 to obtain the uvicorn default, which is setting it to the
    $WEB_CONCURRENCY environment variable if available, or 1. Default: 0."""

    env_file: str = ""
    """File with environment variables that uvicorn loads, without overriding variables that are already set. Set to ''
    if you don't want to use this. Default: ''."""

    timeout_worker_healthcheck: _NonNegativeInt = 5
    """Maximum number of seconds to wait for a worker to respond to a healthcheck. Not available in older uvicorn
    versions. Default: 5."""

    def as_uvicorn_config_dict(self) -> dict[str, Any]:
        """Converts UvicornProductionConfigSection to a dictionary suitable for Uvicorn configuration."""
        uvicorn_config_dict = asdict(self)
        _pop_unset(uvicorn_config_dict, workers=0, env_file="", timeout_worker_healthcheck=5)
        return uvicorn_config_dict


@attributes_doc
@dataclass(frozen=True)
class UvicornLoggingConfigSection(ConfigSectionBase):
    """ConfigSection for uvicorn, settings related to logging."""

    set_default_log_config: bool = True
    """If True, the default LOG_CONFIG of uvicorn is used; if False, 'log_config' is used. Default: True"""

    log_config: str = ""
    """Logging configuration file. Options: dictConfig() formats: .json, .yaml. Any other format will be processed with
    fileConfig(). Set the formatters.default.use_colors and formatters.access.use_colors values to override the
    auto-detected behavior. If you wish to use a YAML file for your logging config, you will need to include PyYAML as
    a dependency for your project or install uvicorn with the [standard] optional extras. A file requires
    'set_default_log_config' to be False; '' then means that uvicorn gets no log configuration. Default: ''."""

    log_level: _LogLevel = ""
    """Sets the log level. Options: 'critical', 'error', 'warning', 'info', 'debug', 'trace'. Set to '' to keep the
    level of the log configuration, which is 'info' for the uvicorn default log configuration. Default: ''."""

    access_log: bool = True
    """Whether or not to have an access log, without changing log level. Default: True."""

    use_colors: Annotated[int, Field(ge=-1, le=1)] = -1
    """Colored log output: -1 = auto-detect, 0 = never, 1 = always. Applies only to the uvicorn default log configuration
    and requires set_default_log_config = true for 0 and 1; with your own log_config, set use_colors in that file.
    Default: -1."""

    def __post_init__(self) -> None:
        if self.set_default_log_config and self.log_config:
            raise ValueError("set set_default_log_config = false to use log_config")
        if not self.set_default_log_config and self.use_colors >= 0:
            raise ValueError("use_colors requires set_default_log_config = true; set colors in your log_config")

    def as_uvicorn_config_dict(self) -> dict[str, Any]:
        """Converts UvicornLoggingConfigSection to a dictionary suitable for Uvicorn configuration."""
        uvicorn_config_dict = asdict(self)
        uvicorn_config_dict.pop("set_default_log_config")
        if self.set_default_log_config:
            uvicorn_config_dict.pop("log_config")
        else:
            if not self.log_config:
                uvicorn_config_dict["log_config"] = None
        if not self.log_level:
            uvicorn_config_dict.pop("log_level")
        if self.use_colors < 0:
            uvicorn_config_dict.pop("use_colors")
        else:
            uvicorn_config_dict["use_colors"] = self.use_colors != 0
        return uvicorn_config_dict


@attributes_doc
@dataclass(frozen=True)
class UvicornImplementationConfigSection(ConfigSectionBase):  # pylint: disable=too-many-instance-attributes
    """ConfigSection for uvicorn, settings related to implementation."""

    loop: _Loop = "auto"
    """Set the event loop implementation. The uvloop implementation provides greater performance, but is not compatible
    with Windows or PyPy. Options: 'auto', 'none', 'asyncio', 'uvloop',
    'zuvloop' (depending on the uvicorn version) or '<module>:<attribute>'. Default: 'auto'."""

    http: _Http = "auto"
    """Set the HTTP protocol implementation. The httptools implementation provides greater performance, but is not
    compatible with PyPy. Options: 'auto', 'h11', 'httptools', 'zttp' (depending on the uvicorn version)
    or '<module>:<attribute>'. Default: 'auto'."""

    ws: _Ws = "auto"
    """Sets the WebSockets protocol implementation. Either of the websockets and wsproto packages are supported. Use
    'none' to ignore all websocket requests. Options: 'auto', 'none', 'websockets', 'websockets-sansio' (depending on the
    uvicorn version), 'wsproto' or '<module>:<attribute>'. Default: 'auto'."""

    ws_max_size: _NonNegativeInt = 16777216
    """Sets the WebSockets max message size, in bytes. Please note that this can be used only with the default
    websockets protocol. Default: 16777216."""

    ws_max_queue: _NonNegativeInt = 32
    """Sets the maximum length of the WebSocket incoming message queue. Please note that this can be used only with the
    default websockets protocol. Default: 32."""

    ws_ping_interval: _NonNegativeFloat = 20.0
    """Sets the WebSockets ping interval, in seconds. Please note that this can be used only with the default
    websockets protocol. Default: 20.0."""

    ws_ping_timeout: _NonNegativeFloat = 20.0
    """Sets the WebSockets ping timeout, in seconds. Please note that this can be used only with the default websockets
    protocol. Default: 20.0."""

    lifespan: Literal["auto", "on", "off"] = "auto"
    """Sets the Lifespan protocol implementation. Options: 'auto', 'on', 'off'. Default: 'auto'."""

    h11_max_incomplete_event_size: Annotated[int, Field(ge=1)] = 16384
    """Sets the maximum number of bytes to buffer of an incomplete event. Only available for h11 HTTP protocol
    implementation. Default: '16384' (16 KB)."""

    ws_per_message_deflate: bool = True
    """Whether or not to enable per-message-deflate compression of WebSocket messages. Default: True."""

    http2: bool = False
    """Whether or not to enable HTTP/2, which requires http = 'zttp' and the zttp package. Not available in older
    uvicorn versions. Default: False."""

    reset_contextvars: bool = False
    """Whether or not to run each request with fresh context variables, which hides those set in the lifespan or by
    external instrumentation. Not available in older uvicorn versions. Default: False."""

    def as_uvicorn_config_dict(self) -> dict[str, Any]:
        """Converts UvicornImplementationConfigSection to a dictionary suitable for Uvicorn configuration."""
        uvicorn_config_dict = asdict(self)
        _pop_unset(uvicorn_config_dict, ws_per_message_deflate=True, http2=False, reset_contextvars=False)
        return uvicorn_config_dict


@attributes_doc
@dataclass(frozen=True)
class UvicornApplicationInterfaceConfigSection(ConfigSectionBase):
    """ConfigSection for uvicorn, settings related to application interface."""

    interface: Literal["auto", "asgi3", "asgi2", "wsgi"] = "auto"
    """Select ASGI3, ASGI2, or WSGI as the application interface. Note that WSGI mode always disables WebSocket
    support, as it is not supported by the WSGI interface. Options: 'auto', 'asgi3', 'asgi2', 'wsgi'. Warning: 
    Uvicorn's native WSGI implementation is deprecated, you should switch to a2wsgi (pip install a2wsgi).
    Default: 'auto'."""

    def as_uvicorn_config_dict(self) -> dict[str, Any]:
        """Converts UvicornApplicationInterfaceConfigSection to a dictionary suitable for Uvicorn configuration."""
        return asdict(self)


@attributes_doc
@dataclass(frozen=True)
class UvicornHTTPConfigSection(ConfigSectionBase):
    """ConfigSection for uvicorn, settings related to HTTP."""

    root_path: str = ""
    """Set the ASGI root_path for applications submounted below a given URL path; default: ''."""

    proxy_headers: bool = True
    """Whether or not to enable X-Forwarded-Proto, X-Forwarded-For to populate remote address info. Default: True,
    but is restricted to only trusting connecting IPs in the forwarded-allow-ips configuration."""

    set_default_forwarded_allow_ips: bool = True
    """If True, trust the uvicorn default: the $FORWARDED_ALLOW_IPS environment variable if available, otherwise the
    loopback address. If False, trust only what is listed in 'forwarded_allow_ips'. Default: True."""

    forwarded_allow_ips: list[str] = field(default_factory=lambda: [])
    """List of IP Addresses, IP Networks, or literals (e.g. UNIX Socket path) to trust with proxy headers. An empty list
    trusts nobody. The literal '*' trusts everyone, so any client can then spoof its address. A non-empty list requires
    'set_default_forwarded_allow_ips' to be False. Default: []."""

    server_header: bool = True
    """Whether or not to enable default Server header; default: True."""

    date_header: bool = True
    """Whether or not to enable default Date header; default: True. Note: This flag doesn't have effect on the
    websockets implementation."""

    headers: list[tuple[str, str]] = field(default_factory=lambda: [])
    """Headers to add to every response, as [name, value] pairs. Default: []."""

    def __post_init__(self) -> None:
        if self.set_default_forwarded_allow_ips and self.forwarded_allow_ips:
            raise ValueError("set set_default_forwarded_allow_ips = false to use forwarded_allow_ips")

    def as_uvicorn_config_dict(self) -> dict[str, Any]:
        """Converts UvicornHTTPConfigSection to a dictionary suitable for Uvicorn configuration."""
        uvicorn_config_dict = asdict(self)
        uvicorn_config_dict.pop("set_default_forwarded_allow_ips")
        _pop_unset(uvicorn_config_dict, headers=[])
        if self.set_default_forwarded_allow_ips:
            uvicorn_config_dict.pop("forwarded_allow_ips")
        return uvicorn_config_dict


@attributes_doc
@dataclass(frozen=True)
class UvicornHTTPSConfigSection(ConfigSectionBase):
    """ConfigSection for uvicorn, settings related to HTTPS.
    To understand more about the SSL context options, please refer to the Python documentation."""

    ssl_keyfile: str = ""
    """Pathlike string that specifies where to find the SSL key file; default: '', which implies not set."""

    ssl_keyfile_password: str = ""
    """The password to decrypt the ssl key; default: '', which implies not set."""

    ssl_certfile: str = ""
    """The SSL certificate file."""

    ssl_version: int = ssl.PROTOCOL_TLS_SERVER
    """The SSL version to use; default: ssl.PROTOCOL_TLS_SERVER."""

    ssl_cert_reqs: Annotated[int, Field(ge=0, le=2)] = ssl.CERT_NONE
    """Whether client certificate is required; default: ssl.CERT_NONE."""

    ssl_ca_certs: str = ""
    """The CA certificates file; default: '', which implies not set."""

    ssl_ciphers: str = ""
    """The ciphers to use; default: '', which implies the default ciphers of Python's ssl module."""

    def as_uvicorn_config_dict(self) -> dict[str, Any]:
        """Converts UvicornHTTPSConfigSection to a dictionary suitable for Uvicorn configuration."""
        uvicorn_config_dict = asdict(self)
        if not self.ssl_keyfile:
            uvicorn_config_dict.pop("ssl_keyfile")
        if not self.ssl_keyfile_password:
            uvicorn_config_dict.pop("ssl_keyfile_password")
        if not self.ssl_certfile:
            uvicorn_config_dict.pop("ssl_certfile")
        if not self.ssl_ca_certs:
            uvicorn_config_dict.pop("ssl_ca_certs")
        if not self.ssl_ciphers:
            # explicit None: older uvicorn versions default to the weak 'TLSv1' list when omitted
            uvicorn_config_dict["ssl_ciphers"] = None
        return uvicorn_config_dict


@attributes_doc
@dataclass(frozen=True)
class UvicornResourceLimitsConfigSection(ConfigSectionBase):
    """ConfigSection for uvicorn, settings related to resource limits."""

    limit_concurrency: int = -1
    """Maximum number of concurrent connections or tasks to allow, before issuing HTTP 503 responses. Useful for
    ensuring known memory usage patterns even under over-resourced loads. A negative number implies not set.
    Default: -1."""

    limit_max_requests: int = -1
    """Maximum number of requests to service before terminating the process. Useful when running together with a
    process manager, for preventing memory leaks from impacting long-running processes. A negative number implies
    not set. Default: -1."""

    backlog: _NonNegativeInt = 2048
    """Maximum number of connections to hold in backlog. Relevant for heavy incoming traffic. Default: 2048."""

    limit_max_requests_jitter: _NonNegativeInt = 0
    """Maximum number of requests randomly added to limit_max_requests, so that workers don't all restart at the same
    time. Not available in older uvicorn versions. Default: 0."""

    def as_uvicorn_config_dict(self) -> dict[str, Any]:
        """Converts UvicornResourceLimitsConfigSection to a dictionary suitable for Uvicorn configuration."""
        uvicorn_config_dict = asdict(self)
        _pop_unset(uvicorn_config_dict, limit_max_requests_jitter=0)
        if self.limit_concurrency < 0:
            uvicorn_config_dict.pop("limit_concurrency")
        if self.limit_max_requests < 0:
            uvicorn_config_dict.pop("limit_max_requests")
        return uvicorn_config_dict


@attributes_doc
@dataclass(frozen=True)
class UvicornTimeoutsConfigSection(ConfigSectionBase):
    """ConfigSection for uvicorn, settings related to timeouts."""

    timeout_keep_alive: _NonNegativeInt = 5
    """Close Keep-Alive connections if no new data is received within this timeout. Default: 5."""

    timeout_graceful_shutdown: int = -1
    """Maximum number of seconds to wait for graceful shutdown. After this timeout, the server will start terminating
    requests. A negative number implies not set. Default: -1."""

    def as_uvicorn_config_dict(self) -> dict[str, Any]:
        """Converts UvicornTimeoutsConfigSection to a dictionary suitable for Uvicorn configuration."""
        uvicorn_config_dict = asdict(self)
        if self.timeout_graceful_shutdown < 0:
            uvicorn_config_dict.pop("timeout_graceful_shutdown")
        return uvicorn_config_dict


@attributes_doc
@dataclass(frozen=True)
class UvicornConfigSection(ConfigSectionBase):  # pylint: disable=too-many-instance-attributes
    """ConfigSection for uvicorn."""

    application: UvicornApplicationConfigSection = UvicornApplicationConfigSection()
    socket_binding: UvicornSocketBindingConfigSection = UvicornSocketBindingConfigSection()
    development: UvicornDevelopmentConfigSection = UvicornDevelopmentConfigSection()
    production: UvicornProductionConfigSection = UvicornProductionConfigSection()
    logging: UvicornLoggingConfigSection = UvicornLoggingConfigSection()
    implementation: UvicornImplementationConfigSection = UvicornImplementationConfigSection()
    application_interface: UvicornApplicationInterfaceConfigSection = UvicornApplicationInterfaceConfigSection()
    http: UvicornHTTPConfigSection = UvicornHTTPConfigSection()
    https: UvicornHTTPSConfigSection = UvicornHTTPSConfigSection()
    resource_limits: UvicornResourceLimitsConfigSection = UvicornResourceLimitsConfigSection()
    timeouts: UvicornTimeoutsConfigSection = UvicornTimeoutsConfigSection()

    def as_uvicorn_config_dict(self) -> dict[str, Any]:
        """Converts UvicornConfigSection to a dictionary suitable for Uvicorn configuration."""

        uvicorn_config_dict = (
            self.application.as_uvicorn_config_dict()
            | self.socket_binding.as_uvicorn_config_dict()
            | self.development.as_uvicorn_config_dict()
            | self.production.as_uvicorn_config_dict()
            | self.logging.as_uvicorn_config_dict()
            | self.implementation.as_uvicorn_config_dict()
            | self.application_interface.as_uvicorn_config_dict()
            | self.http.as_uvicorn_config_dict()
            | self.https.as_uvicorn_config_dict()
            | self.resource_limits.as_uvicorn_config_dict()
            | self.timeouts.as_uvicorn_config_dict()
        )
        return uvicorn_config_dict
