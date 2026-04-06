# ARM Automation

Python tooling for automating the Relativity ARM (Archive & Restore Manager) workspace restoration workflow.

## Overview

This project automates checklist steps tracked in Smartsheet for restoring ARM-archived Relativity workspaces. Key capabilities:

- **Smartsheet integration** — read rows to identify which step to execute; write results back (status, timestamps, outputs, errors)
- **ArchiveInformation.xml parsing** — extract metadata from ARM archive XML and export to CSV or pass downstream as a Python dict
- **Modular step execution** — each checklist step is a discrete Python function registered with a step runner, callable independently or in sequence

## Project structure

```
arm_automation/
  __init__.py            # Package root
  config.py              # Environment-variable-based configuration
  archive_parser.py      # XML parser for ArchiveInformation.xml
  smartsheet_client.py   # Lightweight Smartsheet REST API client
  step_runner.py         # Step registry and execution framework
  steps/
    __init__.py           # Auto-imports all step modules
    parse_archive_info.py # Step: parse archive XML, export CSV
tests/
  fixtures/
    ArchiveInformation.xml  # Sample ARM archive metadata
  test_config.py
  test_archive_parser.py
  test_step_runner.py
  test_parse_archive_step.py
```

## Setup

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Set required environment variables:

```bash
export SMARTSHEET_API_KEY="your-api-key"

# Optional — custom CA bundle for Zscaler environments
export REQUESTS_CA_BUNDLE="/path/to/custom-ca-bundle.pem"

# Optional — HTTP request timeout in seconds (default: 30)
export REQUEST_TIMEOUT="60"
```

## Usage

### Parse an ArchiveInformation.xml file

```python
from arm_automation import archive_parser

data = archive_parser.parse(r"\\server\share\ArchiveInformation.xml")
print(data["ArchiveInformation/WorkspaceName"])

# Export to CSV
archive_parser.to_csv(data, "output.csv")
```

### Run a checklist step

```python
from arm_automation.config import Config
from arm_automation.step_runner import StepContext, run_step
import arm_automation.steps  # registers all built-in steps

result = run_step(
    "parse_archive_info",
    StepContext(params={"archive_xml_path": r"\\server\share\ArchiveInformation.xml"}),
)
print(result.success, result.outputs)
```

### Smartsheet client

```python
from arm_automation.config import Config
from arm_automation.smartsheet_client import SmartsheetClient

cfg = Config.from_env()
client = SmartsheetClient(cfg)

sheet = client.get_sheet("YOUR_SHEET_ID")
columns = client.list_columns("YOUR_SHEET_ID")
```

## Running tests

```bash
pytest tests/ -v
```

## Streamlit app

The repository also includes a Streamlit app (`streamlit_app.py`) that can serve as a lightweight UI for triggering or monitoring automation steps:

```bash
streamlit run streamlit_app.py
```

## Design decisions

- **Smartsheet REST API vs SDK**: The client uses `requests` directly against the REST API. This keeps the dependency footprint small and gives full control over HTTP behaviour — important for corporate environments with Zscaler TLS inspection. Column IDs and sheet schemas are not hard-coded; they are passed by the caller.
- **XML parsing**: Uses `xml.etree.ElementTree` (stdlib). No `lxml` dependency unless needed.
- **CA bundle handling**: The `Config` object reads `REQUESTS_CA_BUNDLE` and surfaces a `.verify` property ready for `requests`. TLS verification is **never** disabled.
