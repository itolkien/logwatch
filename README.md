# LogWatch

A CLI tool for real-time log monitoring and analysis.

## Features

- Real-time log file monitoring
- Pattern search with context lines
- Log statistics and analysis
- Support for multiple log formats
- Colorized terminal output
- Filter by log level

## Installation

```bash
git clone https://github.com/itolkien/logwatch.git
cd logwatch
pip install -e .
```

Or install dependencies:

```bash
pip install typer rich python-dateutil
```

## Usage

### Watch logs in real-time

```bash
logwatch watch /var/log/app.log
```

Filter by level:
```bash
logwatch watch /var/log/app.log --level ERROR
```

### Search logs

```bash
logwatch search /var/log/app.log --pattern "timeout" --context 2
```

### Show statistics

```bash
logwatch stats /var/log/app.log
```

Output:
```
Log Analysis
File: /var/log/app.log
Lines: 15,432

┏━━━━━━━━━┳━━━━━━━┳━━━━━━━┓
┃ Level   ┃ Count ┃     % ┃
┡━━━━━━━━━╇━━━━━━━╇━━━━━━━┩
│ ERROR   │   234 │  1.5% │
│ WARNING │   567 │  3.7% │
│ INFO    │12,345 │ 80.0% │
└─────────┴───────┴───────┘

Top Errors:
  1. Connection timeout: 89
  2. Authentication failed: 67
```

### Tail

```bash
logwatch tail /var/log/app.log -n 20
```

### Validate

```bash
logwatch validate /var/log/app.log
```

## Commands

| Command | Description |
|---------|-------------|
| watch | Monitor log in real-time |
| search | Search through logs |
| stats | Show statistics |
| tail | Show last N lines |
| validate | Validate log format |

## Supported Formats

- Python logging: `2026-03-27 10:15:32 - app - ERROR - Message`
- ISO timestamp: `2026-03-27T10:15:32Z ERROR Message`
- JSON logs: `{"timestamp": "...", "level": "ERROR", "message": "..."}`
- Plain text

## Requirements

- Python 3.8+
- typer
- rich
- python-dateutil

## License

MIT