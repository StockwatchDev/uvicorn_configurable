# Configuration Options #

This document provides a tabular overview of the configuration options available in the `uvicorn_configurable` module.
For clarity, the division into subsections as done in the [uvicorn documentation](https://www.uvicorn.org/settings/)
is followed here as well. The description of the options is taken from the
[uvicorn documentation](https://www.uvicorn.org/settings/), with minor modifications where needed.

Values outside the listed options, negative numbers where they have no meaning and a `port` above 65535 are
rejected with a `ValidationError` when the configuration is loaded.

The examples assume that your config class has a field `uvicorn_config: UvicornConfigSection`. Every section below is
then a TOML table within `uvicorn_config`; if you name the field differently, the table names change accordingly.

TOML has no value for "nothing", so some options have a special value that means "not set", in which case `uvicorn`
decides:

| **Options** | **Not set** |
| --- | --- |
| `app`, `app_dir`, `env_file`, `uds`, `log_level`, `ssl_keyfile`, `ssl_keyfile_password`, `ssl_certfile`, `ssl_ca_certs`, `ssl_ciphers` | `""` |
| `fd`, `limit_concurrency`, `limit_max_requests`, `timeout_graceful_shutdown` | any negative number |
| `use_colors` | `-1` |
| `workers` | `0` |
| `reload_dirs`, `reload_includes`, `reload_excludes`, `headers` | `[]` |

Options marked with ² don't exist in older `uvicorn` versions, such as 0.30. They are only passed on if you change
their default; on a version that lacks them, `uvicorn` then fails to start.

## Application ##

TOML table: `[uvicorn_config.application]`

| **Option** | **Type** | **Default** | **Description** |
| --- | --- | --- | --- |
| app | str | "" | The ASGI application to run, in the format `<module>:<attribute>`. Set to `""` if supplying the app instance. |
| factory | bool | False | Whether to treat `app` as an application factory, i.e., a `() -> <ASGI app>` callable. |
| app_dir | str | "" | Directory to add to `sys.path` to look for the app in. Only supported by `uvicorn.run`. |

## SocketBinding ##

TOML table: `[uvicorn_config.socket_binding]`

| **Option** | **Type** | **Default** | **Description** |
| --- | --- | --- | --- |
| host | str | "127.0.0.1" | Bind socket to this host. Use `'0.0.0.0'` to make the application available on your local network. |
| port | int | 8000 | Bind to a socket with this port. |
| uds | str | "" | Bind to a UNIX domain socket, e.g., `'/tmp/uvicorn.sock'`. |
| fd | int | -1 | Bind to socket from this file descriptor. |

## Development ##

TOML table: `[uvicorn_config.development]`

| **Option** | **Type** | **Default** | **Description** |
| --- | --- | --- | --- |
| reload | bool | False | Whether to enable auto-reload. Requires `app` to be set; `workers` is then ignored. |
| reload_dirs | list[str] | [] | Directories to watch for Python file changes. Default: empty list, which implies to watch the current directory. |
| reload_includes | list[str] | [] | Glob patterns of files to watch besides the Python files. Requires `watchfiles`. |
| reload_excludes | list[str] | [] | Glob patterns of files not to watch. Requires `watchfiles`. |
| reload_delay | float | 0.25 | Seconds between checks whether a reload is needed. |

## Production ##

TOML table: `[uvicorn_config.production]`

| **Option** | **Type** | **Default** | **Description** |
| --- | --- | --- | --- |
| workers | int | 0 | Number of worker processes. Defaults to environment variable `$WEB_CONCURRENCY` or 1. |
| env_file | str | "" | File with environment variables to load. Variables that are already set are not overridden. |
| timeout_worker_healthcheck² | int | 5 | Seconds to wait for a worker to respond to a healthcheck. |

² Not available in older `uvicorn` versions.

## Logging ##

TOML table: `[uvicorn_config.logging]`

| **Option** | **Type** | **Default** | **Description** |
| --- | --- | --- | --- |
| set_default_log_config | bool | True | Whether to use the default log configuration of `uvicorn`. |
| log_config | str | "" | Logging configuration file. Requires `set_default_log_config = false`, otherwise it is rejected. Supports `dictConfig()` formats (.json, .yaml); other files are processed with `fileConfig()`. With `set_default_log_config = false`, `""` means no log configuration. |
| log_level | str | "" | Log level (`'critical'`, `'error'`, `'warning'`, `'info'`, `'debug'`, `'trace'`). `""` keeps the level of the log configuration. |
| access_log | bool | True | Whether to enable an access log without changing the log level. |
| use_colors | int | -1 | Colored log output: `-1` = auto-detect, `0` = never, `1` = always. `0` and `1` require `set_default_log_config = true`, otherwise they are rejected; with your own `log_config`, set `use_colors` in that file. |

## Implementation ##

TOML table: `[uvicorn_config.implementation]`

| **Option** | **Type** | **Default** | **Description** |
| --- | --- | --- | --- |
| loop | str | "auto" | Event loop implementation (`'auto'`, `'none'`, `'asyncio'`, `'uvloop'`, `'zuvloop'`¹ or `'<module>:<attribute>'`). |
| http | str | "auto" | HTTP protocol implementation (`'auto'`, `'h11'`, `'httptools'`, `'zttp'`¹ or `'<module>:<attribute>'`). |
| ws | str | "auto" | WebSocket protocol implementation (`'auto'`, `'none'`, `'websockets'`, `'websockets-sansio'`¹, `'wsproto'` or `'<module>:<attribute>'`). |
| ws_max_size | int | 16777216 | Max WebSocket message size in bytes. |
| ws_max_queue | int | 32 | Max WebSocket incoming message queue length. |
| ws_ping_interval | float | 20.0 | WebSocket ping interval in seconds. |
| ws_ping_timeout | float | 20.0 | WebSocket ping timeout in seconds. |
| lifespan | str | "auto" | Lifespan protocol implementation (`'auto'`, `'on'`, `'off'`). |
| h11_max_incomplete_event_size | int | 16384 | Max bytes for buffering an incomplete event (h11). |
| ws_per_message_deflate | bool | True | Compress WebSocket messages with per-message-deflate. |
| http2² | bool | False | Enable HTTP/2. Requires `http = "zttp"` and the `zttp` package. |
| reset_contextvars² | bool | False | Run each request with fresh context variables, hiding those set in the lifespan or by instrumentation. |

¹ Depending on the `uvicorn` version.

² Not available in older `uvicorn` versions.

## ApplicationInterface ##

TOML table: `[uvicorn_config.application_interface]`

| **Option** | **Type** | **Default** | **Description** |
| --- | --- | --- | --- |
| interface | str | "auto" | Select ASGI3, ASGI2, or WSGI as the application interface. |

## HTTP ##

TOML table: `[uvicorn_config.http]`

| **Option** | **Type** | **Default** | **Description** |
| --- | --- | --- | --- |
| root_path | str | "" | ASGI root path for submounted applications. |
| proxy_headers | bool | True | Enable `X-Forwarded-*` headers for remote address info. |
| set_default_forwarded_allow_ips | bool | True | Trust the `uvicorn` default instead of `forwarded_allow_ips`, see below. |
| forwarded_allow_ips | list[str] | [] | Trusted IPs for proxy headers, see below. |
| server_header | bool | True | Enable the default `Server` header. |
| date_header | bool | True | Enable the default `Date` header. |
| headers | list[tuple[str, str]] | [] | Headers to add to every response, e.g. `[["x-frame-options", "DENY"]]`. |

Which clients are trusted with proxy headers:

| `set_default_forwarded_allow_ips` | `forwarded_allow_ips` | Who is trusted |
| --- | --- | --- |
| `true` (default) | leave out | The `uvicorn` default: `$FORWARDED_ALLOW_IPS` if set, otherwise loopback. |
| `false` | `["10.0.0.1"]` | Only the listed addresses. |
| `false` | `[]` | Nobody. |
| `false` | `["*"]` | Everyone, so any client can spoof its address. |

A non-empty `forwarded_allow_ips` with `set_default_forwarded_allow_ips = true` is rejected.

## HTTPS ##

TOML table: `[uvicorn_config.https]`

| **Option** | **Type** | **Default** | **Description** |
| --- | --- | --- | --- |
| ssl_keyfile | str | "" | SSL key file path. |
| ssl_keyfile_password | str | "" | Password for SSL key. |
| ssl_certfile | str | "" | SSL certificate file. |
| ssl_version | int | ssl.PROTOCOL_TLS_SERVER | SSL version. |
| ssl_cert_reqs | int | ssl.CERT_NONE | Whether client certificates are required. |
| ssl_ca_certs | str | "" | CA certificates file path. |
| ssl_ciphers | str | "" | Ciphers to use. `""` implies the default ciphers of Python's `ssl` module. |

## ResourceLimits ##

TOML table: `[uvicorn_config.resource_limits]`

| **Option** | **Type** | **Default** | **Description** |
| --- | --- | --- | --- |
| limit_concurrency | int | -1 | Max concurrent connections/tasks. Negative implies not set. |
| limit_max_requests | int | -1 | Max requests before terminating the process. Negative implies not set. |
| backlog | int | 2048 | Max connections to hold in backlog. |
| limit_max_requests_jitter² | int | 0 | Max random addition to `limit_max_requests`, so workers don't restart all at once. |

² Not available in older `uvicorn` versions.

## Timeouts ##

TOML table: `[uvicorn_config.timeouts]`

| **Option** | **Type** | **Default** | **Description** |
| --- | --- | --- | --- |
| timeout_keep_alive | int | 5 | Close Keep-Alive connections after timeout (seconds). |
| timeout_graceful_shutdown | int | -1 | Max seconds for graceful shutdown before termination. Negative implies not set. |

## Uvicorn ##

Collects all of the above sections.

| **Section** | **Type** | **Default** | **Description** |
| --- | --- | --- | --- |
| application | UvicornApplicationConfigSection | default instance | See [Application](#application). |
| socket_binding | UvicornSocketBindingConfigSection | default instance | See [SocketBinding](#socketbinding). |
| development | UvicornDevelopmentConfigSection | default instance | See [Development](#development). |
| production | UvicornProductionConfigSection | default instance | See [Production](#production). |
| logging | UvicornLoggingConfigSection | default instance | See [Logging](#logging). |
| implementation | UvicornImplementationConfigSection | default instance | See [Implementation](#implementation). |
| application_interface | UvicornApplicationInterfaceConfigSection | default instance | See [ApplicationInterface](#applicationinterface). |
| http | UvicornHTTPConfigSection | default instance | See [HTTP](#http). |
| https | UvicornHTTPSConfigSection | default instance | See [HTTPS](#https). |
| resource_limits | UvicornResourceLimitsConfigSection | default instance | See [ResourceLimits](#resourcelimits). |
| timeouts | UvicornTimeoutsConfigSection | default instance | See [Timeouts](#timeouts). |
