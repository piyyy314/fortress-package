<div align="center">

# ⛨ FORTRESS // PROCESS DEFENSE PACKAGE

**PROCESS MONITORING · ALERT DISPATCH · TCP TARPIT**

[![License: MIT](https://img.shields.io/badge/license-MIT-16a34a.svg?style=for-the-badge)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-3776ab.svg?style=for-the-badge&logo=python)](https://www.python.org/)

*A lightweight standard-library Python package for process monitoring, alert logging, and TCP tarpitting experiments.*

**Validation status:** a local `unittest` suite is provided in `test_fortress.py` (8 tests). Run it from the repository root with `python -m unittest test_fortress`. No GitHub Actions CI workflow is currently configured, so no live CI badge is shown.

</div>


## Run local tests\n\n```bash\npython -m unittest test_fortress\n```\n\n## Features

- **Process Sentinel** — Monitors running processes for anomalous behaviour
- **Tarpit** — Slows down and traps malicious actors
- **Alerts** — Real-time alerting system for security events
- **Logging** — Structured event logging via `fortress.log`

## Requirements

- Python 3.8+ (standard library only)

## Installation

```bash
git clone https://github.com/piyyy314/fortress-package.git
cd fortress-package
```

## Usage

```bash
python fortress_main.py
```

## Modules

| Module | Description |
|--------|-------------|
| `fortress_main.py` | Entry point — startup and heartbeat logging |
| `process_sentinel.py` | Process monitoring and anomaly detection |
| `tarpit.py` | Connection tarpitting to slow attackers |
| `alerts.py` | Alert dispatch system |

## License

MIT — see [LICENSE](LICENSE) for details.
