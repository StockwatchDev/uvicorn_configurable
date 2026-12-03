# Changelog #

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.2.0] - Unreleased ##

### Added 0.2.0 ###

- Support for Python 3.14 and 3.15.
- Run `uvicorn` with only a config file: `python -m uvicorn_configurable -c config.toml`, or call
  `run_uvicorn_from_cli()`. Both use the new `UvicornStandaloneConfig`.
- All config section classes can be imported from `uvicorn_configurable`.
- A `uvicorn` extra that installs `uvicorn` 0.30 or newer.
- Options `app_dir`, `env_file`, `headers`, `reload_includes`, `reload_excludes`, `reload_delay`,
  `ws_per_message_deflate`, `http2`, `reset_contextvars`, `limit_max_requests_jitter` and
  `timeout_worker_healthcheck`.

### Changed 0.2.0 ###

- Project metadata follows the packaging specifications (PEP 621, PEP 639, PEP 735).
- Development requires Poetry 2.2 or newer.
- `log_level` defaults to `""`, so it no longer overrides the levels in a `log_config` file. If you set
  `set_default_log_config = false` without a `log_config`, set `log_level` explicitly to keep info logging.
- `ssl_ciphers` defaults to `""`, which implies the default ciphers of Python's `ssl` module.
- Invalid option values and out-of-range numbers are rejected with a `ValidationError`.
- A non-empty `forwarded_allow_ips` is rejected unless `set_default_forwarded_allow_ips` is `false`; it used to be
  silently ignored.
- A `log_config` is rejected unless `set_default_log_config` is `false`; it used to be silently ignored.
- `use_colors` `0` or `1` is rejected if `set_default_log_config` is `false`; it used to be silently ignored.
- Requires `application_settings` 0.6.0 or newer, because of a bug with boolean values in older versions.

### Fixed 0.2.0 ###

- The default `ssl_ciphers = "TLSv1"` disabled the AES-GCM and ChaCha20 suites and listed unauthenticated ones.
- Negative values other than -1 for `limit_concurrency`, `limit_max_requests` and `timeout_graceful_shutdown`
  were passed on to uvicorn.

### Removed 0.2.0 ###

- Support for Python 3.10.

## [0.1.0] - 2025-01-22 ##

### Added 0.1.0 ###

- Configuration for uvicorn.
- Documentation.

[//]: # (Header for a release: ## [1.1.0] - 2023-09-01)

[//]: # (Sections: Added / Changed / Deprecated / Removed / Fixed)
