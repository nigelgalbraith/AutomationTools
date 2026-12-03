
# Automation Tools Loader

A modular, configuration-driven automation framework built around a single execution loader.

This project provides a structured way to build and run automation tools using:

- A centralized loader
- Tool-specific constants modules
- JSON configuration files
- Structured execution pipelines
- Explicit validation rules
- Dependency management
- Reusable utility modules

---

## Overview

`AutomationLoader.py` is the main execution entry point.

Each automation tool is defined through a constants module that specifies:

- Configuration file paths
- Required dependencies
- Validation rules
- Available actions
- Pipeline execution states
- User requirements

The loader manages common execution tasks while tool-specific functionality remains in separate modules.

### Available Tools

- **Text Creator** — Downloads HTML pages, extracts structured data, generates prompts, and produces text using Ollama.
- **Web Crawler** — Performs web searches and website crawling, processes results, and provides an HTML results viewer.
- **Ubuntu ISO Editor** — Creates customized Ubuntu Desktop installation ISOs using Autoinstall YAML configurations.
- **Function Utility** — Provides function inspection and usage information.
- **Router Configuration** — Decodes, extracts, edits and re-encodes router backups using JSON model specifications and configurable paths.
- **File Consolidation** — Extracts archives, consolidates files, removes binary duplicates and organizes files by extension, year and month.
- **Remove Duplicates** — Identifies binary duplicate files, retains copies based on creation dates, moves redundant files while preserving directory structure, and optionally compresses and cleans up removed files.
- **YouTube Downloader** — Installs and updates yt-dlp, downloads YouTube playlists in configurable audio and video formats, and maintains a download archive to prevent repeated downloads.
- **Downloads** — Downloads files from configured URL lists, supports optional archive extraction, identifies missing files and maintains download tracking information.
- **Torrent Downloader** — Identifies missing library items, searches and filters torrent results using Prowlarr, removes duplicate torrents and submits selected results to KTorrent.

The framework supports additional tools through its constants-module registration system.

---

## Architecture

### 1. Loader

**AutomationLoader.py**

Responsible for:

- Loading registered constants modules
- Checking and installing dependencies
- Loading JSON configuration files
- Validating configuration structure
- Displaying configuration documentation
- Building tool and action menus
- Selecting configuration groups
- Preparing execution plans
- Requesting confirmation
- Executing pipeline states
- Reporting execution results

The loader contains no tool-specific implementation logic.

### 2. Constants Modules

Located in:

```text
constants/
```

Each tool defines its configuration and execution behaviour.

Common constants include:

- `CONFIG_PATH`
- `TOOL_TYPE`
- `CONFIG_DOC`
- `VALIDATION_CONFIG`
- `SECONDARY_VALIDATION`
- `REQUIRED_USER`
- `PLAN_COLUMN_ORDER`
- `OPTIONAL_PLAN_COLUMNS`
- `DEPENDENCIES`
- `ACTIONS`
- `PIPELINE_STATES`

Constants modules connect the loader to functions implemented in the relevant utility modules.

### 3. Configuration

Located in:

```text
config/
```

Each tool has a corresponding JSON configuration file.

Configuration is organized into named groups, with the structure determined by the tool.

For example:

```json
{
  "GNOME": {
    "iso_keys": {
      "source_iso": "~/Downloads/ubuntu-26.04.1-desktop-amd64.iso",
      "autoinstall_path": "ISOEditor/autoInstall/ubuntu2604AutoInstall/ubuntu-26.04.1-desktop-amd64-gnome.yaml",
      "output_iso": "~/Downloads/ubuntu-26.04.1-desktop-amd64-gnome.iso"
    }
  }
}
```

Each group represents a configuration profile that can be selected for execution.

The loader supports selecting individual groups or the `All` option where applicable.

### 4. Documentation

Located in:

```text
doc/
```

Tool documentation is stored in JSON files containing:

- `EXAMPLE`
- `DESCRIPTION`

The loader uses these files to display structured configuration help.

### 5. Utility Modules

Located in:

```text
modules/
```

Utility modules contain reusable functionality used by the constants modules and execution pipelines.

Examples include:

- `browser_utils.py`
- `display_utils.py`
- `docker_utils.py`
- `function_utils.py`
- `iso_utils.py`
- `json_utils.py`
- `ollama_utils.py`
- `package_utils.py`
- `router_utils.py`
- `file_consolidation_utils.py`
- `state_machine_utils.py`
- `system_utils.py`
- `web_download_utils.py`
- `web_extract_utils.py`
- `ytdlp_utils.py`
- `download_utils.py`
- `torrent_utils.py`
- `prowlarr_client_utils.py`
- `ktorrent_client_utils.py`

This separates implementation logic from configuration and execution management.

The shared `modules/json_utils.py` provides `load_json()` for one file path or an ordered list of file paths, and `validate_json_schema()` for one configuration dictionary or a list of dictionaries. Validation rules come from external JSON Schema files whose paths are passed explicitly by constants. The validator checks the schema, applies the same schema to each supplied configuration, and returns the original data unchanged on success. Configured PRE steps retain loaded and validated configurations in the execution context for later use without unnecessary reloading or schema validation.

`load_json()` propagates file errors and includes the file path in JSON and text decoding errors. Schema validation prints `[OK] <label> schema validated successfully.` by default. Invalid schemas or configurations print `[FAILED] <label>: ...` and raise `ValueError`; configuration errors identify property paths such as `$.field` or `$[0].field`. Validation stops at the first invalid configuration, reporting its schema errors. The pipeline records an already reported validation error without printing it again.

AutomationTools additionally requires each JSON file loaded by `load_json()` to contain an object at its root and raises `TypeError` otherwise.

---

## Pipeline Execution Model

Each action references an execution state defined in `PIPELINE_STATES`.

A pipeline contains an ordered list of steps.

Example:

```python
PIPELINE_STATES = {
    "DOWNLOAD_MISSING": {
        "pipeline": [
            *FILTER_DOWNLOADS_EXEC,
            *VIEW_MISSING_FILES_EXEC,
            *DOWNLOAD_MISSING_FILES_EXEC,
        ],
        "label": "DOWNLOAD_MISSING_FILES_COMPLETE",
    },
}
```

Individual pipeline steps specify:

- `phase` — Execution phase
- `fn` — Function to execute
- `args` — Function arguments
- `result` — Context key for the returned value
- `when` — Optional execution condition

Example:

```python
FILTER_DOWNLOADS_EXEC = [
    {
        "phase": "exec",
        "fn": filter_downloads,
        "args": [
            "meta",
        ],
        "result": "filtered",
    },
]
```

Subsequent steps can use results stored in the execution context.

Example:

```python
VIEW_MISSING_FILES_EXEC = [
    {
        "phase": "exec",
        "fn": view_missing_files,
        "args": [
            "filtered",
        ],
        "when": "filtered",
        "result": "view_missing_files_result",
    },
]
```

### Pipeline Phases

Supported pipeline phases are:

- `pre` — Preparation and validation
- `exec` — Main action execution

Each configuration group maintains its own execution context,
which is shared between the PRE and EXEC phases.

The loader executes eligible pipeline steps in their configured order.

### Argument Resolution

Pipeline arguments can reference configuration values,
execution context values or literal values.

Supported argument references include:

- `job` — Selected configuration group name
- `meta` — Selected configuration group data
- `ctx` — Current execution context
- `meta.section.key` — Nested configuration value
- `ctx.result_key` — Nested execution context value
- Previously stored result keys

Arguments are resolved before the function is executed.

### Execution Conditions

The optional `when` field determines whether a step is executed.

Conditions can reference configuration values or previously
stored execution results.

Steps with unmet conditions are skipped.

### Result Handling

Function return values are stored unchanged under their
configured result keys.

This includes:

- Boolean values
- Dictionaries
- Lists
- Strings
- Numbers
- None

Return-value truthiness does not determine pipeline success.

Returned values can be used as arguments or execution
conditions in subsequent steps.

### Error Handling

Both PRE and EXEC continue processing eligible steps
after an exception.

The execution context records step information under the
reserved `steps` key.

Step information includes:

- Function name
- Execution phase
- Execution status
- Result key
- Error information when applicable

Supported step statuses include:

- pending
- running
- success
- skipped
- failed

Exceptions from function execution, argument resolution
and condition evaluation are recorded as step failures.

Previously reported exceptions are not printed again.

If any PRE step fails, the loader returns to the action
menu without proceeding to confirmation or execution.

EXEC continues processing remaining eligible steps,
allowing independent operations and cleanup to complete.

Pipeline success is determined by the absence of
recorded step failures.

---

## Directory Structure

```text
AutomationTools/
│
├── AutomationLoader.py
├── README.md
│
├── constants/
│   ├── FunctionConstants.py
│   ├── TextCreatorConstants.py
│   ├── WebCrawlerConstants.py
│   ├── UbuntuISOEditorConstants.py
│   ├── RouterConstants.py
│   ├── FileConsolidationConstants.py
│   ├── RemoveDuplicatesConstants.py
│   ├── YouTubeConstants.py
│   ├── DownloadConstants.py
│   └── TorrentConstants.py
│
├── config/
│   ├── FunctionsConfig.json
│   ├── TextCreator.json
│   ├── WebCrawler.json
│   ├── UbuntuISOEditor.json
│   ├── RouterConfig.json
│   ├── FileConsolidation.json
│   ├── RemoveDuplicates.json
│   ├── YouTube.json
│   ├── Download.json
│   └── Torrent.json
│
├── doc/
│   ├── FunctionDoc.json
│   ├── TextCreatorDoc.json
│   ├── WebCrawlerDoc.json
│   ├── UbuntuISOEditorDoc.json
│   ├── RouterDoc.json
│   ├── FileConsolidationDoc.json
│   ├── RemoveDuplicatesDoc.json
│   ├── YouTubeDoc.json
│   ├── DownloadDoc.json
│   ├── DownloadReadMe.md
│   └── TorrentDoc.json
│
├── modules/
│   ├── browser_utils.py
│   ├── display_utils.py
│   ├── docker_utils.py
│   ├── download_utils.py
│   ├── function_utils.py
│   ├── iso_utils.py
│   ├── json_utils.py
│   ├── ollama_utils.py
│   ├── package_utils.py
│   ├── router_utils.py
│   ├── file_consolidation_utils.py
│   ├── state_machine_utils.py
│   ├── system_utils.py
│   ├── web_download_utils.py
│   ├── web_extract_utils.py
│   ├── ytdlp_utils.py
│   ├── torrent_utils.py
│   ├── prowlarr_client_utils.py
│   └── ktorrent_client_utils.py
│
├── textCreator/
│   ├── promptTemplates/
│   └── promptTemplates-sample/
│
├── webCrawler/
│   └── viewer/
│       ├── WebCrawler.html
│       ├── css/
│       ├── images/
│       └── js/
│
├── ISOEditor/
│   └── autoInstall/
│       └── ubuntu2604AutoInstall/
│           ├── ubuntu-26.04.1-desktop-amd64-gnome.yaml
│           └── ubuntu-26.04.1-desktop-amd64-kde.yaml
│
├── settings/
│   └── downloads/
│       ├── links_to_json.py
│       ├── input_links.txt
│       └── links/
│
└── docker/
    ├── ollama/
    │   └── docker-compose.yml
    └── scripts/
        └── pull_ollama_models.sh
```

The framework can be extended with additional tools, configurations, documentation and utility modules.

---

## Installation

### Requirements

- Python 3.10+
- Python 3.11+ for File Consolidation and Remove Duplicates
- Linux environment
- Tool-specific Python and system dependencies
- Docker for functionality that uses containerized services

Dependencies vary depending on the selected tool.

Examples include:

- `xorriso`
- `python3-yaml`
- `python3-selenium`
- `chromium`
- `chromium-driver`

The loader checks declared dependencies and can install missing APT packages when required.

### Setup

Clone or download the project and open its root directory.

Configure the required JSON files and tool-specific resources before execution.

Example configurations are provided in:

```text
config/
```

Update the supplied configuration files to suit your environment
before executing the corresponding tool.

---

## Running the Loader

From the project root:

```bash
python3 AutomationLoader.py
```

The loader displays the registered tools.

Select a tool, choose an action, and select the relevant configuration group.

Execution then proceeds through the configured pipeline.

### Direct Tool Selection

A tool can be launched directly using its constants module.

Text Creator:

```bash
python3 AutomationLoader.py --constants constants.TextCreatorConstants
```

Web Crawler:

```bash
python3 AutomationLoader.py --constants constants.WebCrawlerConstants
```

Ubuntu ISO Editor:

```bash
python3 AutomationLoader.py --constants constants.UbuntuISOEditorConstants
```

Function Utility:

```bash
python3 AutomationLoader.py --constants constants.FunctionConstants
```

Router Configuration:

```bash
python3 AutomationLoader.py --constants constants.RouterConstants
```

File Consolidation:

```bash
python3 AutomationLoader.py --constants constants.FileConsolidationConstants
```

Remove Duplicates:

```bash
python3 AutomationLoader.py --constants constants.RemoveDuplicatesConstants
```

YouTube Downloader:

```bash
python3 AutomationLoader.py --constants constants.YouTubeConstants
```

Downloads:

```bash
python3 AutomationLoader.py --constants constants.DownloadConstants
```

Torrent Downloader:

```bash
python3 AutomationLoader.py --constants constants.TorrentConstants
```

### Plan-Only Mode

The loader supports plan-only execution:

```bash
python3 AutomationLoader.py --constants constants.UbuntuISOEditorConstants --plan-only
```

This prepares the selected action without performing its main execution phase.

Dependency checks and installations may still occur.

---

## Configuration System

Each tool defines its configuration paths in its constants module.

Example:

```python
CONFIG_PATH = "config/UbuntuISOEditor.json"
TOOL_TYPE = "UbuntuISOEditor"
CONFIG_DOC = "doc/UbuntuISOEditorDoc.json"
```

### Primary Validation

Primary validation checks required configuration sections.

```python
VALIDATION_CONFIG = {
    "required_job_fields": {
        "iso_keys": dict,
    },
}
```

### Secondary Validation

Secondary validation checks required fields within a section.

```python
SECONDARY_VALIDATION = {
    "iso_keys": {
        "required_job_fields": {
            "source_iso": str,
            "autoinstall_path": str,
            "output_iso": str,
        },
    },
}
```

### Runtime Validation

Tools can perform additional validation through their pipeline functions.

For example, Ubuntu ISO Editor validates:

- Source ISO paths
- Autoinstall YAML files
- Output ISO destinations
- Ubuntu Desktop installation metadata
- Required YAML structure
- Existing output files

Validation requirements depend on the selected tool.

---

## Text Creator

The Text Creator automates the collection of HTML content, extraction of structured information, prompt generation and text creation using an LLM backend.

### Features

- Download HTML pages
- Extract structured fields from HTML
- Save extracted information
- Generate prompts from templates
- Start and stop Ollama
- Generate text using configured models
- Execute individual processing stages
- Run the complete workflow

### Configuration

```text
config/TextCreator.json
```

Constants:

```text
constants/TextCreatorConstants.py
```

Documentation:

```text
doc/TextCreatorDoc.json
```

Prompt templates:

```text
textCreator/promptTemplates/
```

Sample templates:

```text
textCreator/promptTemplates-sample/
```

### Available Actions

- Download HTML pages
- Extract fields from HTML
- Update prompts
- Start Ollama
- Generate text
- Stop Ollama
- Run All
- Show config help
- Cancel

### Workflow

1. Download configured HTML pages.
2. Extract structured information from the downloaded content.
3. Save the extracted information.
4. Generate prompts using the configured templates.
5. Start Ollama when required.
6. Generate text using the selected model.
7. Save the generated output.
8. Stop Ollama when requested.

Individual actions can be executed independently.

### Ollama Integration

Ollama-related functionality is implemented in:

```text
modules/ollama_utils.py
```

Docker configuration is located in:

```text
docker/ollama/docker-compose.yml
```

Supporting scripts are located in:

```text
docker/scripts/
```

---

## Web Crawler

The Web Crawler provides tools for searching websites, crawling pages, processing collected results and viewing the output.

### Features

- Web search
- Photon-based crawling
- Selenium-based crawling
- Combined crawling workflows
- Result processing and merging
- JSON result generation
- HTML-based results viewer

### Configuration

```text
config/WebCrawler.json
```

Constants:

```text
constants/WebCrawlerConstants.py
```

Documentation:

```text
doc/WebCrawlerDoc.json
```

### Available Actions

- Search Web
- Crawl with Photon
- Crawl with Selenium
- Run All
- View Results
- Show config help
- Cancel

### Workflow

1. Select a configured crawler group.
2. Choose the required search or crawling action.
3. Execute the configured crawler.
4. Process and merge collected results where applicable.
5. Save results in JSON format.
6. Open saved results using the HTML viewer.

### Web Crawler Viewer

The viewer is located in:

```text
webCrawler/viewer/
```

Main page:

```text
webCrawler/viewer/WebCrawler.html
```

Supporting files:

```text
webCrawler/viewer/js/WebCrawler.js
webCrawler/viewer/css/WebCrawler.css
```

The viewer provides a separate interface for inspecting saved crawler results.

### Supporting Modules

Web crawling functionality uses utility modules including:

- `browser_utils.py`
- `web_download_utils.py`
- `web_extract_utils.py`
- `json_utils.py`

---

## Ubuntu ISO Editor

The Ubuntu ISO Editor creates customized Ubuntu Desktop installation ISOs by embedding an Autoinstall YAML configuration.

### Features

- GNOME and KDE configuration groups
- Support for additional compatible Ubuntu Desktop versions
- Explicit source ISO paths
- Explicit Autoinstall YAML paths
- Explicit output ISO filenames
- Interactive storage selection during installation
- Preservation of existing ISO boot configuration
- Embedded YAML verification
- Boot metadata verification
- Protection against overwriting existing files

### Configuration

```text
config/UbuntuISOEditor.json
```

Constants:

```text
constants/UbuntuISOEditorConstants.py
```

Documentation:

```text
doc/UbuntuISOEditorDoc.json
```

Utility module:

```text
modules/iso_utils.py
```

### Available Actions

- Create Ubuntu ISO
- Show config help
- Cancel

### Configuration Groups

Example:

```json
{
  "GNOME": {
    "iso_keys": {
      "source_iso": "~/Downloads/ubuntu-26.04.1-desktop-amd64.iso",
      "autoinstall_path": "ISOEditor/autoInstall/ubuntu2604AutoInstall/ubuntu-26.04.1-desktop-amd64-gnome.yaml",
      "output_iso": "~/Downloads/ubuntu-26.04.1-desktop-amd64-gnome.iso"
    }
  },
  "KDE": {
    "iso_keys": {
      "source_iso": "~/Downloads/ubuntu-26.04.1-desktop-amd64.iso",
      "autoinstall_path": "ISOEditor/autoInstall/ubuntu2604AutoInstall/ubuntu-26.04.1-desktop-amd64-kde.yaml",
      "output_iso": "~/Downloads/ubuntu-26.04.1-desktop-amd64-kde.iso"
    }
  }
}
```

### ISO Creation Process

1. Select `Create Ubuntu ISO`.
2. Select GNOME, KDE or All.
3. Validate the configured source ISO, YAML and output paths.
4. Confirm execution.
5. Create the customized ISO using xorriso.
6. Verify the embedded YAML.
7. Verify the ISO boot metadata.
8. Publish the completed ISO to its configured output path.

Each configuration group defines its own YAML and output ISO.

There is no separate YAML selection menu.

### Adding Another Ubuntu Version

Additional Ubuntu versions can be configured by adding another group to `config/UbuntuISOEditor.json`.

Example:

```json
{
  "GNOME-NewVersion": {
    "iso_keys": {
      "source_iso": "/path/to/source.iso",
      "autoinstall_path": "/path/to/autoinstall.yaml",
      "output_iso": "/path/to/output.iso"
    }
  }
}
```

No changes to the constants or ISO utility modules are required solely to add another configuration group.

Compatibility depends on the Ubuntu Desktop source ISO and installer.

---

## Router Configuration

The Router Configuration utility automates decoding, viewing, editing, encoding, and verification of supported router configuration backups.

Each router job uses a model specification, an original configuration backup, and a router details file containing replacement values.

AutomationTools processes configured files without interactive editing or credential prompts.

### Features

- Validate router model specifications and configuration paths.
- Display selected router processing operations.
- View router specifications and router details.
- Decode and extract supported router backups.
- View key-value and XML configuration settings.
- Edit supported configuration fields using JSON-defined replacement values.
- View edited settings.
- Encode and verify generated router backups.
- Safely replace generated files and directories.
- Execute the full router workflow using Run All.

### Files and Directories

| File | Purpose |
|---|---|
| `constants/RouterConstants.py` | Router actions, function registry, validation, and pipelines |
| `modules/router_utils.py` | Operation builders, dispatcher, validation, credential handling, and file operations |
| `modules/router_encryption_utils.py` | Encryption, decryption, signatures, and checksums |
| `modules/router_format_utils.py` | Wrappers, encoding, compression, and archive processing |
| `modules/router_config_utils.py` | Configuration viewing, editing, and validation |
| `schemas/RouterSchema.json` | Router model specification schema |
| `config/RouterConfig.json` | Router jobs and configured paths |
| `doc/RouterDoc.json` | Router configuration help |
| `doc/RouterSpecificationTemplate.json` | Router specification template |
| `routers/model_specs/` | Router model specifications |
| `routers/model_specs/ModelSpecsReadMe.md` | Router specification documentation |
| `routers/details/RouterDetailsReadMe.md` | Router details documentation |

### Dependencies

The Router utility declares:

- `openssl`
- `python3-cryptography`
- `python3-jsonschema`

The selected model specification determines which registered mechanisms are used.

### Running the Router Utility

Start AutomationLoader:

```bash
python3 AutomationLoader.py
```

Select **Router Configuration** from the available tools.

Alternatively, launch it directly:

```bash
python3 AutomationLoader.py --constants constants.RouterConstants
```

### Available Actions

| Action | Description |
|---|---|
| Validate Router Configuration | Validate the selected router job and display its operations |
| View Router Model Specifications | Display router model specifications |
| View Router Details | Display configured replacement values |
| View Router Details Help | Display router details documentation |
| Decode Router Configuration | Decode and extract a router backup |
| View Decoded Router Configuration | Display original configuration fields |
| Edit Router Configuration | Apply replacement values |
| View Edited Router Configuration | Display updated fields |
| Encode Router Configuration | Encode and verify the edited backup |
| Run All Steps | Execute the complete configured workflow |
| Show Config Help | Display configuration documentation |
| Cancel | Exit the utility |

The utility can process a selected router group or multiple configured groups, depending on the action.

### Router Architecture

Router processing separates pipeline orchestration from individual processing functions.

`constants/RouterConstants.py` defines the declarative pipelines and `ROUTER_FUNCTIONS` registry.

The registry contains functions for:

- Encoding and decoding.
- Encode and decode validation.
- Configuration extraction.
- Format checking.
- Checksums.
- Configuration editing and validation.
- Configuration viewing and validation.

`modules/router_utils.py` contains the operation resolver, builders, and dispatcher:

```python
resolve_router_operations()
build_encode_operations()
build_decode_operations()
build_edit_operations()
build_view_operations()
run_router_operations()
```

`resolve_router_operations()` selects registered functions from the model specification.

The builders arrange the applicable validators and processing operations in the required order.

`run_router_operations()` executes the ordered transformations and passes returned results between them.

The pipelines control the workflow by calling individual functions and passing results through the execution context.

Processing implementations are organised by responsibility:

- `router_encryption_utils.py` — Cryptography, signatures, and checksums.
- `router_format_utils.py` — Backup formats, wrappers, encoding, compression, and archives.
- `router_config_utils.py` — Configuration parsing, viewing, editing, and validation.
- `router_utils.py` — Router preparation, operation building, execution, and safe output handling.

The model specifications select reusable processing mechanisms rather than manufacturer-specific scripts.

### Router Configuration File

Router jobs are defined in:

```text
config/RouterConfig.json
```

Each top-level group represents a configured router job.

Example:

```json
{
  "router_one": {
    "model_specs_path": "routers/model_specs/Spark_SmartModem_VRV9517-spec.json",
    "model_specs_readme_path": "routers/model_specs/ModelSpecsReadMe.md",
    "template_config_path": "~/Documents/AutomationToolsData/routers/templates/router_one.cfg",
    "template_router_password_path": "~/Documents/AutomationToolsData/routers/templatePasswords/router_one_password.txt",
    "target_router_password_path": "~/Documents/AutomationToolsData/routers/targetPasswords/router_one_password.txt",
    "router_details_path": "~/Documents/AutomationToolsData/routers/details/router_one_details.json",
    "router_details_readme_path": "routers/details/RouterDetailsReadMe.md",
    "decoded_config_archive_path": "~/Documents/AutomationToolsData/routers/decoded/router_one_decoded.tar.gz",
    "decoded_config_path": "~/Documents/AutomationToolsData/routers/decoded/router_one_decoded",
    "edited_config_path": "~/Documents/AutomationToolsData/routers/edited/router_one_edited",
    "encoded_config_path": "~/Documents/AutomationToolsData/routers/encoded/router_one_encoded.cfg"
  }
}
```

Additional router jobs use separate groups with their own paths and replacement values.

### Router Configuration Keys

| Key | Description |
|---|---|
| `model_specs_path` | Router model specification JSON |
| `model_specs_readme_path` | Router specification documentation |
| `template_config_path` | Original encrypted router backup |
| `template_router_password_path` | Template password file, when required |
| `target_router_password_path` | Target password file, when required |
| `template_device_key_path` | Template device-key file, when required |
| `target_device_key_path` | Target device-key file, when required |
| `router_details_path` | Replacement settings JSON |
| `router_details_readme_path` | Router details documentation |
| `decoded_config_archive_path` | Saved decoded payload |
| `decoded_config_path` | Extracted configuration directory |
| `edited_config_path` | Edited configuration directory |
| `encoded_config_path` | Final encoded router backup |

Paths may use `~` for the user's home directory.

Password and device-key requirements are determined by the model specification.

### Supported Router Models

| Router | Model | Backup Format | Configuration Format |
|---|---|---|---|
| Spark SmartModem | VRV9517 | Legacy OpenSSL AES-256-CBC, Base64, TAR/GZIP | Key-value |
| Vodafone Ultra Hub | DGA0130VDF | Technicolor THENC | Not established |
| Vodafone Huawei HG659 | HG659 | Fixed-key AES-256-CBC, signed zlib | XML |

**Spark SmartModem VRV9517**

Supports backup decoding, archive extraction, key-value viewing and editing, encoding, and local verification.

**Vodafone Huawei HG659**

Supports fixed-key AES-256-CBC, RSA/MD5 signing and verification, XML configuration processing, and encryption of supported protected Wi-Fi password fields.

**Vodafone Ultra Hub DGA0130VDF**

The specification describes the THENC backup wrapper and device-key requirements.

THENC parsing and relevant validation are implemented. Complete THENC decryption, encryption, authentication, and signing are not established.

The configuration editing format is not established.

Compatibility depends on the router hardware and firmware revision.

### Router Model Specifications

The specification files are stored in:

```text
routers/model_specs/
```

AutomationTools and TestingTools use the same model specification structure and `schemas/RouterSchema.json`.

Each specification defines:

- Router model, hardware, and firmware.
- Backup codec settings.
- Encryption and key derivation.
- Wrappers, archives, signatures, and checksums.
- Encode and decode processing order.
- Encoding-only parameters where required.
- Configuration format and editing settings.
- Logical configuration field mappings.

The specification's `router_specs` object contains the required `model`, `firmware`, `hardware`, `codec`, `encode`, and `edit` properties.

Unused supported settings are represented by `null` where permitted by the schema.

See `routers/model_specs/ModelSpecsReadMe.md` for the complete explanation.

### Router Credentials

Credential paths are configured in `RouterConfig.json`.

The model specification declares whether a password or binary device key is required.

The supported mechanisms include password-derived encryption, fixed-key encryption, and device-specific key requirements.

Required credentials must be available for the corresponding operation.

Password files and private router backups should not be committed to public repositories.

### Router Details

The router details JSON file contains the replacement configuration values.

For example:

```json
{
  "wifi_2g_ssid": "RouterTwo_2G",
  "wifi_2g_password": "example-password-123",
  "wifi_5g_ssid": "RouterTwo_5G",
  "wifi_5g_password": "example-password-456"
}
```

Each key must correspond to a supported logical field in the router specification's `config_fields` array.

The actual configuration key or XML selector is defined in the model specification, not in the router details file.

Only mapped and supported fields can be modified.

Protected fields are processed using the registered field encryption and decryption functions where applicable.

See `routers/details/RouterDetailsReadMe.md` for details.

### Router Workflow

#### 1. Validate

The utility loads the router model specification and validates it against `schemas/RouterSchema.json`.

It also validates configuration mappings, paths, and applicable router inputs.

Validation displays the selected Encode, Decode, Edit, and View operation lists.

#### 2. Decode

The utility:

1. Loads the model specification.
2. Builds the selected decoding operations.
3. Reads the original router backup and required credentials.
4. Validates and decodes the backup.
5. Saves the decoded payload.
6. Extracts the configuration where the format supports extraction.

#### 3. View Decoded Configuration

The utility reads the supported configuration file and displays the mapped fields.

Protected fields may be decrypted for viewing when the required mechanism is supported.

#### 4. Edit

The utility loads the router details JSON and compares the requested replacements against the decoded configuration.

Supported fields are updated using the selected configuration editor.

Protected replacement values are encrypted where required.

The edited configuration is saved to the configured output.

#### 5. View Edited Configuration

The utility reads the edited configuration and displays the supported mapped fields.

This allows the configured replacements to be checked before encoding.

#### 6. Encode

The utility:

1. Loads and validates the model specification.
2. Builds the selected encoding operations.
3. Reads the edited configuration and required credentials.
4. Reconstructs the required payload format.
5. Applies encryption, encoding, wrappers, and signing where specified.
6. Verifies the generated backup where supported.
7. Saves the final encoded output.

### Run All Steps

**Run All Steps** executes the configured router workflow in pipeline order.

The pipeline coordinates validation, decoding, viewing, editing, encoding, and output handling.

Each step returns its result for use by subsequent steps.

Failures are recorded, and the reported pipeline outcome reflects failed steps.

### Output Handling

AutomationTools writes generated files and directories to the configured destinations.

Existing generated outputs may be replaced automatically.

The save operations use staged output handling and rollback where applicable to avoid leaving partially written results.

Original router backups should be preserved separately.

A locally verified backup is not guaranteed to be accepted by physical router firmware.

### Adding Another Router Model

1. Start with `doc/RouterSpecificationTemplate.json`.
2. Set the router model, firmware, hardware, and codec parameters.
3. Set the encode and decode processing order.
4. Define supported configuration editing settings.
5. Map the supported configuration fields.
6. Validate the specification against `schemas/RouterSchema.json`.
7. Add a corresponding group to `config/RouterConfig.json`.
8. Configure the input, output, and credential paths.
9. Test the required decoding, editing, encoding, and verification operations.

A router using existing registered algorithms generally needs only a new specification and configuration entry.

A new algorithm or backup format requires a reusable implementation in the appropriate utility module and registration in `ROUTER_FUNCTIONS`.

### Important Notes

- Use backups from the correct router hardware and firmware revision.
- Keep original router backups unchanged.
- Keep credential files private.
- Edit only supported mapped fields.
- Verify generated configurations before using them.
- Physical-router restore compatibility requires separate testing.

---

## File Consolidation

The File Consolidation utility automates the extraction, consolidation,
duplicate removal and organization of files from configured source directories.

### Features

- Recursively search source directories for archives
- Extract ZIP and TAR archives
- Process nested archives
- Consolidate files into a flat destination directory
- Prevent filename overwrites using numeric suffixes
- Detect and remove files with identical binary contents
- Organize files by configurable file extensions
- Organize remaining files into an Unknown directory
- Organize files by modification year
- Organize files by modification month
- Support multiple independent configuration groups
- Execute individual processing stages
- Run the complete workflow

### Configuration

```text
config/FileConsolidation.json
```

Constants:

```text
constants/FileConsolidationConstants.py
```

Documentation:

```text
doc/FileConsolidationDoc.json
```

Utility module:

```text
modules/file_consolidation_utils.py
```

### Configuration Sections

| Section | Description |
|---|---|
| `file_keys` | Source directory, destination directory and archive extensions |
| `organization_keys` | File category directories and associated file extensions |
| `year_keys` | Directories to organize by modification year |
| `month_keys` | Directories and year patterns to organize by modification month |

Each configuration group defines its own source, destination and
organization settings.

Additional configuration groups can be added without modifying the
constants or utility module.

### Available Actions

- Consolidate Files
- Remove Duplicate Files
- Organize Files
- Organize Files by Year
- Organize Files by Month
- Run All
- Show config help
- Cancel

### Archive Extraction

The utility recursively searches the source directory for configured
archive extensions.

Supported archive formats include:

- ZIP
- TAR
- TAR.GZ
- TGZ
- TAR.BZ2
- TAR.XZ

Archives are extracted within the source directory. Nested archives
are also processed.

Original archives are retained.

### File Consolidation

Ordinary files are recursively collected from the source directory
and moved into a flat destination directory.

Recognized archives are excluded from the file move.

Filename collisions are resolved by appending numeric suffixes,
preventing existing destination files from being overwritten.

### Duplicate File Removal

Duplicate files are identified using SHA-256 fingerprints and
byte-for-byte comparison.

Duplicate detection is based on binary file contents rather than
filenames, extensions, file sizes or modification dates.

Identical files with different filenames are treated as duplicates.

One copy is retained and redundant copies are removed.

### File Organization

Files are organized using configurable file extension lists.

Default categories include:

- Documents
- Spreadsheets
- Images
- Video
- Music
- HTML
- Unknown

The Unknown category is processed last and collects files remaining
in the consolidation directory.

Category directories and file extensions are defined in the JSON
configuration.

### Year and Month Organization

Files can be organized into year and month subdirectories using
their filesystem modification timestamps.

Year directories use the YYYY format.

Month directories use the MM-Month format, such as 01-January
and 12-December.

Year directory patterns are configurable. The default patterns
support years from 1900 to 2099.

Example directory structure:

```text
Consolidated/
├── Documents/
│   ├── 2024/
│   │   ├── 01-January/
│   │   └── 12-December/
│   └── 2025/
│       ├── 03-March/
│       └── 06-June/
├── Spreadsheets/
├── Images/
├── Video/
├── Music/
├── HTML/
└── Unknown/
```

### Workflow

1. Validate the configured source and destination directories.
2. Find and extract configured archives.
3. Collect ordinary files from the source directory.
4. Move files into the consolidation directory.
5. Remove duplicate files.
6. Organize files by file extension.
7. Organize files by modification year.
8. Organize files by modification month.

Individual actions can be executed independently.

Run All executes the complete workflow in pipeline order.

### Running the File Consolidation Utility

Start AutomationLoader:

```bash
python3 AutomationLoader.py
```

Alternatively, launch the utility directly:

```bash
python3 AutomationLoader.py --constants constants.FileConsolidationConstants
```

### Important Notes

- Ordinary files are moved rather than copied.
- Original archives are retained.
- Repeated consolidation may extract retained archives again.
- Duplicate removal permanently deletes redundant files.
- Duplicate detection identifies exact binary duplicates, not similar files.
- Year and month organization use modification dates rather than creation dates.
- ZIP extraction may not preserve original modification timestamps.
- Execution failures are recorded by the loader.
- Important files should be backed up before processing.

---
## Remove Duplicates

The Remove Duplicates utility identifies duplicate files, moves redundant
copies to a separate directory and optionally compresses and cleans up
the removed files.

### Features

- Recursively scan source directories
- Identify binary duplicates using SHA-256 and byte comparison
- Retain the oldest or newest copy
- Preserve relative directory structures
- Prevent filename overwrites using numeric suffixes
- Compress removed files into ZIP archives
- Verify archive integrity and file contents before cleanup
- Exclude previously generated archives
- Support multiple independent configuration groups
- Execute individual processing stages
- Run the complete workflow

### Configuration

```text
config/RemoveDuplicates.json
```

Constants:

```text
constants/RemoveDuplicatesConstants.py
```

Documentation:

```text
doc/RemoveDuplicatesDoc.json
```

Shared utility modules:

```text
modules/file_consolidation_utils.py
modules/system_utils.py
```

### Available Actions

- Find Duplicate Files
- Move Duplicate Files
- Compress Removed Files
- Run All
- Show config help
- Cancel

### Configuration Groups

Example:

```json
{
  "Files": {
    "duplicate_keys": {
      "source_directory": "~/Downloads/Source",
      "removed_files_directory": "~/Downloads/RemovedDuplicates",
      "remove_latest_creation_date": true,
      "compress_removed_files": true,
      "archive_name": "RemovedDuplicates"
    }
  }
}
```

### Configuration Keys

| Key | Description |
|---|---|
| `source_directory` | Directory recursively scanned for duplicate files |
| `removed_files_directory` | Destination directory for redundant copies |
| `remove_latest_creation_date` | True retains the oldest copy. False retains the newest copy |
| `compress_removed_files` | Enable compression and cleanup of removed files |
| `archive_name` | Base filename for the generated ZIP archive |

### Workflow

1. Validate source and removed-files directories.
2. Find duplicate files.
3. Determine which copies should be retained.
4. Move redundant copies while preserving directory structure.
5. Find removed files awaiting compression.
6. Compress removed files when enabled.
7. Verify archive integrity and file contents.
8. Clean up successfully archived files.

Individual actions can be executed independently.

Run All executes the complete workflow in pipeline order.

### Running the Remove Duplicates Utility

Start AutomationLoader:

```bash
python3 AutomationLoader.py
```

Alternatively, launch the utility directly:

```bash
python3 AutomationLoader.py --constants constants.RemoveDuplicatesConstants
```

### Important Notes

- Source and removed-files directories must not overlap.
- Duplicate detection identifies exact binary duplicates, not similar files.
- File modification time is used when creation time is unavailable.
- Original relative directory structures are preserved.
- Existing archives are retained using timestamp suffixes.
- Compression settings apply to both Run All and Compress Removed Files.
- Removed files are retained when compression is disabled.
- Cleanup requires successful archive verification.
- Important files should be backed up before processing.

---

## YouTube Downloader

The YouTube Downloader automates the downloading of YouTube playlists
in configurable audio and video formats using yt-dlp.

### Features

- Install and update yt-dlp to the latest official stable release
- Open YouTube in Firefox for account authentication
- Extract authentication cookies from Firefox
- Download configured YouTube playlists
- Support multiple audio and video formats
- Convert downloaded audio using FFmpeg
- Automatically create download directories
- Maintain a persistent download archive
- Prevent previously downloaded videos from being downloaded again
- Support multiple independent configuration groups

### Configuration

```text
config/YouTube.json
```

Constants:

```text
constants/YouTubeConstants.py
```

Documentation:

```text
doc/YouTubeDoc.json
```

Utility module:

```text
modules/ytdlp_utils.py
```

Supporting module:

```text
modules/browser_utils.py
```

### Dependencies

The YouTube Downloader declares:

- `firefox-esr`
- `ffmpeg`
- `wget`

Additional requirements include:

- `yt-dlp`
- `deno` or another supported JavaScript runtime

The loader checks and installs declared APT dependencies.

yt-dlp is installed and updated independently using the
Install / Update yt-dlp action.

Deno must be installed separately when required.

### Available Actions

- Install / Update yt-dlp
- Open YouTube / Login
- Download playlist
- Show config help
- Cancel

### Configuration Groups

Each configuration group defines a YouTube playlist, download
directory and output format.

Example:

```json
{
  "Music": {
    "playlist_url": "https://www.youtube.com/playlist?list=EXAMPLE_PLAYLIST_ID",
    "download_path": "~/Downloads",
    "format": "mp3"
  }
}
```

### Configuration Keys

| Key | Description |
|---|---|
| `playlist_url` | YouTube playlist URL |
| `download_path` | Destination directory for downloaded files |
| `format` | Required audio or video output format |

Paths may use `~` for the user's home directory.

Additional playlist groups can be added without modifying the
constants or utility module.

### Supported Formats

Audio formats:

- MP3
- AAC
- FLAC
- M4A
- OPUS
- VORBIS
- WAV
- ALAC

Video formats:

- MP4
- MKV
- WEBM

Audio downloads are extracted and converted to the configured format
using FFmpeg.

Video downloads use the configured merge output format.

### yt-dlp Installation and Updates

The Install / Update yt-dlp action downloads the latest official
stable release from GitHub.

The executable is installed at:

```text
/usr/local/bin/yt-dlp
```

The installation process:

1. Create a temporary download directory.
2. Download the latest yt-dlp executable.
3. Install the executable with the required permissions.
4. Display the installed version.
5. Remove the temporary download directory.

The same action installs yt-dlp when it is missing or replaces
an existing installation.

Installation requires sudo permissions.

A failed download does not overwrite the existing executable.

### Browser Authentication

The Open YouTube / Login action opens YouTube in Firefox.

The user can log into their YouTube account before starting
a playlist download.

yt-dlp extracts authentication cookies directly from Firefox
when the download action is executed.

### Download Archive

Each download directory contains a hidden download archive:

```text
.download_archive.txt
```

For example:

```text
~/Downloads/.download_archive.txt
```

The archive records successfully downloaded YouTube video IDs.

Subsequent downloads skip videos already recorded in the archive.

Moving or deleting downloaded media files does not remove their
entries from the archive.

Each download directory maintains its own download archive.
Configuration groups sharing the same download directory also
share the same archive.

Deleting the archive removes the recorded download history.

### Workflow

1. Install or update yt-dlp when required.
2. Open YouTube and log into the required account.
3. Select Download playlist.
4. Select the configured playlist group.
5. Review the execution plan.
6. Confirm execution.
7. Extract Firefox authentication cookies.
8. Check the download archive.
9. Download and process previously unrecorded playlist items.
10. Record successfully downloaded videos in the download archive.

### Running the YouTube Downloader

Start AutomationLoader:

```bash
python3 AutomationLoader.py
```

Alternatively, launch the utility directly:

```bash
python3 AutomationLoader.py --constants constants.YouTubeConstants
```

### Important Notes

- yt-dlp should be kept up to date because YouTube frequently changes its implementation.
- Installation and updates require sudo permissions.
- A supported JavaScript runtime may be required for YouTube downloads.
- Firefox authentication cookies are used during downloads.
- Download directories are created automatically.
- The download archive is hidden by default.
- Preserve the download archive to prevent repeated downloads.
- Only download content you have permission to download.

---

## Downloads

The Downloads utility automates the downloading of files from
configured URL lists, with optional archive extraction and
missing-file detection.

### Features

- Download files using wget
- Resume interrupted downloads
- Identify missing files before downloading
- Display missing download summaries
- Support multiple independent configuration groups
- Generate links JSON files from text-based URL lists
- Extract ZIP and 7z archives
- Filter extracted files by configurable extensions
- Prevent existing extracted files from being overwritten
- Maintain download tracking information
- Automatically back up updated links JSON files
- Display download tracking updates and extraction errors

### Configuration

```text
config/Download.json
```

Constants:

```text
constants/DownloadConstants.py
```

Documentation:

```text
doc/DownloadDoc.json
doc/DownloadReadMe.md
```

Utility module:

```text
modules/download_utils.py
```

Supporting files and directories:

```text
settings/downloads/
├── links_to_json.py
├── input_links.txt
└── links/
```

### Dependencies

The Downloads utility declares:

- `wget`
- `unzip`
- `p7zip-full`

The loader checks and installs declared APT dependencies.

### Available Actions

- View Missing Files
- Download Missing Files
- Generate Links JSON
- Show Downloads README
- Show config help
- Cancel

### Configuration Groups

Each configuration group defines its download destination,
archive extraction settings and associated links JSON files.

Example:

```json
{
  "Wallpapers": {
    "links": {
      "output_path": "~/Downloads/wallpapers",
      "extract": true,
      "extract_extensions": [".png", ".jpg", ".jpeg", ".webp"],
      "LinksConfigs": [
        "settings/downloads/links/Wallpaper_links.json"
      ]
    }
  }
}
```

Additional download groups can be added without modifying
the constants or utility module.

### Configuration Keys

| Key | Description |
|---|---|
| `output_path` | Destination directory for downloaded and extracted files |
| `extract` | Enable or disable archive extraction |
| `extract_extensions` | File extensions to retain after archive extraction |
| `LinksConfigs` | List of links JSON configuration files |

Paths may use `~` for the user's home directory.

An empty `extract_extensions` list allows all extracted files
to be copied.

### Links Configuration Files

Each links JSON file contains a list of download entries.

Example:

```json
[
  {
    "url": "https://example.com/wallpapers.zip",
    "check_files": []
  }
]
```

Each entry defines a direct download URL and a list of files
used to determine whether another download is required.

Individual entries can override the configuration group's
`extract` and `extract_extensions` settings.

Separate links JSON files should be used for independent
download groups that require different payload files or
destination directories.

### Generating Links JSON

Download URLs can be collected manually or using browser
extensions such as Link Gopher for Firefox.

Place the required direct download URLs in:

```text
settings/downloads/input_links.txt
```

Select Generate Links JSON from the Downloads menu.

Configure the generated JSON file under `LinksConfigs`
in the required configuration group.

Remove unwanted links, duplicate URLs and archive browsing
URLs before generating the configuration.

See `doc/DownloadReadMe.md` for additional usage instructions.

### Missing File Detection

The utility checks the `check_files` list for each download entry.

- Empty `check_files` lists require a download.
- Entries with all configured files present are skipped.
- Entries with one or more missing files require a download.

File detection is based on filenames rather than binary contents.

The missing files display is limited to 20 download entries
by default, with the total missing and skipped counts displayed.

The display limit is controlled by:

```python
MAX_MISSING_DL_DISPLAY = 20
```

The display limit does not restrict the number of downloads
performed.

### Archive Extraction

Supported archive formats:

- ZIP
- 7z

When extraction is enabled, the utility:

1. Downloads the archive.
2. Prepares a temporary extraction directory.
3. Extracts the outer archive.
4. Copies files matching the configured extensions.
5. Updates the links JSON tracking information.
6. Removes the temporary extraction directory after successful processing.

Extracted payload files are copied into a flat destination
directory.

Existing destination files are not overwritten during payload
copying.

Original downloaded archives are retained.

Nested archives are not extracted recursively. Use the File
Consolidation utility for further archive extraction and file
organization.

When extraction is disabled, the downloaded file is retained
without extraction.

### Download Tracking

The `check_files` list is automatically updated following
successful download or payload processing.

Existing links JSON files are backed up using the `.bak`
extension when tracking information is updated.

Successful tracking updates and write errors are displayed
during execution.

Preserve the links JSON files to retain download tracking
information.

Moving or deleting tracked files from the configured destination
directory may cause them to be downloaded again.

### Workflow

1. Collect the required direct download URLs.
2. Generate or prepare the links JSON files.
3. Configure the required download group.
4. Select View Missing Files to inspect pending downloads.
5. Select Download Missing Files.
6. Select the required configuration group or All.
7. Review the execution plan and confirm execution.
8. Download and process missing files sequentially.
9. Update download tracking information.

### Running the Downloads Utility

Start AutomationLoader:

```bash
python3 AutomationLoader.py
```

Alternatively, launch the utility directly:

```bash
python3 AutomationLoader.py --constants constants.DownloadConstants
```

### Important Notes

- Download URLs must point directly to downloadable files.
- Archive browsing URLs may return HTML rather than archives.
- Original downloaded archives are retained.
- Archive extraction is limited to a single level.
- Use File Consolidation for nested archive processing.
- Existing extracted files are checked by filename.
- Download tracking depends on the configured destination directory.
- Preserve links JSON files and their tracking information.
- Only download files that you have permission to download.

---

## Torrent Downloader

The Torrent Downloader provides configuration-driven BitTorrent
automation using Prowlarr and KTorrent.

### Features

- Maintain manually configured wanted lists
- Recursively scan existing library directories
- Generate existing and missing item lists
- Search configured Prowlarr indexers
- Filter results by seeders, size and quality
- Select torrent results
- Detect and remove duplicate torrent submissions
- Support magnet links and torrent files
- Handle HTTP-to-magnet redirects
- Automatically create KTorrent groups
- Configure download and completion directories
- Communicate with KTorrent through D-Bus
- Support multiple independent configuration groups
- Execute individual processing stages
- Run the complete workflow

### Configuration

```text
config/Torrent.json
```

Constants:

```text
constants/TorrentConstants.py
```

Documentation:

```text
doc/TorrentDoc.json
```

Utility modules:

```text
modules/torrent_utils.py
modules/prowlarr_client_utils.py
modules/ktorrent_client_utils.py
```

### Dependencies

The Torrent Downloader declares:

- `ktorrent`

The loader checks and installs declared APT dependencies.

Additional requirements include:

- Prowlarr
- systemd
- User D-Bus session
- busctl

Prowlarr installation and uninstallation are managed through
dedicated actions.

KTorrent must be running in the current user's desktop session
before torrent submission.

### Available Actions

- Install Prowlarr
- Uninstall Prowlarr
- Read wanted list
- Generate existing list
- Find missing files
- Check Prowlarr
- Search torrents
- Filter torrents
- Select torrents
- Check KTorrent
- Ensure KTorrent group
- Prepare download directories
- Configure KTorrent directories
- Remove duplicate torrents
- Submit torrents
- Run all
- Show config help
- Cancel

### Configuration Groups

Each configuration group defines its own wanted list, library
directory, search filters, KTorrent group and download directories.

Additional configuration groups can be added without modifying
the constants or utility modules.

### Configuration Keys

| Key | Description |
|---|---|
| `WantedList` | Manually maintained wanted items text file |
| `LibraryDir` | Existing library directory |
| `ExistingList` | Generated existing items text file |
| `MissingList` | Generated missing items text file |
| `FileExtensions` | File extensions included during library scanning |
| `MaxDisplayLines` | Maximum number of displayed entries |
| `ProwlarrUrl` | Prowlarr server URL |
| `ProwlarrConfigFile` | Prowlarr XML configuration file |
| `ProwlarrTimeout` | Prowlarr API request timeout in seconds |
| `MinimumSeeders` | Minimum required seeders |
| `MinimumSizeMB` | Minimum torrent size in MiB |
| `MaximumSizeMB` | Maximum torrent size in MiB |
| `AllowedQualities` | Permitted quality identifiers |
| `KTorrentGroup` | Destination KTorrent group |
| `DownloadDir` | Active download directory |
| `MoveDir` | Completed download directory |

Paths may use `~` for the user's home directory.

### Wanted, Existing and Missing Lists

The wanted list is maintained manually and contains one item
per line.

The existing list is generated by recursively scanning the
configured library directory for supported file extensions.

The missing list is generated by comparing the wanted list
against the existing list.

The existing and missing lists are regenerated when their
corresponding actions are executed.

### Prowlarr Integration

Prowlarr provides the torrent indexer search functionality.

The API key is retrieved directly from the configured Prowlarr
XML configuration file.

API keys are not stored in the Torrent JSON configuration.

### KTorrent Integration

KTorrent communication uses the current user's D-Bus session.

The utility supports magnet links and torrent files, including
HTTP responses that redirect to magnet links.

Torrent info hashes are used to identify existing torrents
and prevent duplicate submissions.

KTorrent manages downloading and moving completed files.

### Workflow

1. Read the wanted list.
2. Scan the existing library.
3. Generate the missing items list.
4. Check Prowlarr connectivity.
5. Search for missing items.
6. Filter torrent results.
7. Select torrent results.
8. Check KTorrent connectivity.
9. Remove duplicate torrent results.
10. Ensure the configured KTorrent group exists.
11. Prepare download and completion directories.
12. Apply KTorrent directory settings.
13. Submit torrent results to KTorrent.

Individual actions can be executed independently.

Run all executes the complete workflow in pipeline order.

Prowlarr installation and uninstallation are separate actions
and are not included in Run all.

### Running the Torrent Downloader

Start AutomationLoader:

```bash
python3 AutomationLoader.py
```

Alternatively, launch the utility directly:

```bash
python3 AutomationLoader.py --constants constants.TorrentConstants
```

### Important Notes

- Prowlarr must be running and configured with suitable indexers.
- KTorrent must be running in the current user's desktop session.
- The Prowlarr configuration file must be readable.
- Wanted lists are maintained manually.
- Existing and missing lists are regenerated automatically.
- Download and completion directories are created automatically.
- KTorrent directory settings are application-wide.
- Magnet metadata retrieval is asynchronous.
- Successful torrent submission does not guarantee download completion.
- API keys and private configuration data should not be committed
  to public repositories.
- Only download and distribute content you are authorised to use.

---

## Function Utility

The Function Utility provides functionality for inspecting module functions and their usage.

### Features

- Inspect available module functions
- Display function documentation
- Identify function usage
- Display function usage summaries

### Configuration

```text
config/FunctionsConfig.json
```

Constants:

```text
constants/FunctionConstants.py
```

Documentation:

```text
doc/FunctionDoc.json
```

Utility module:

```text
modules/function_utils.py
```

The Function Utility uses the same loader architecture as the other registered tools.

---

## Adding a New Tool

### 1. Create a Constants Module

```text
constants/MyToolConstants.py
```

Define the required constants, including:

- `CONFIG_PATH`
- `TOOL_TYPE`
- `CONFIG_DOC`
- `VALIDATION_CONFIG`
- `ACTIONS`
- `PIPELINE_STATES`

Add other constants required by the loader.

### 2. Create a Configuration File

```text
config/MyTool.json
```

Define the configuration groups and their required settings.

### 3. Create a Documentation File

```text
doc/MyToolDoc.json
```

Include:

- `EXAMPLE`
- `DESCRIPTION`

### 4. Implement Utility Functions

Create or reuse functions in:

```text
modules/
```

Keep tool-specific implementation separate from the loader.

### 5. Register the Tool

Add the constants module to `AVAILABLE_CONSTANTS` in `AutomationLoader.py`.

For example:

```python
AVAILABLE_CONSTANTS = {
    "Text Creation utility": ("constants.TextCreatorConstants", 1000),
    "Web Crawler utility": ("constants.WebCrawlerConstants", 1000),
    "Ubuntu ISO Editor utility": ("constants.UbuntuISOEditorConstants", 1000),
    "My Tool utility": ("constants.MyToolConstants", 1000),
}
```

The example illustrates the registration format. Preserve the other existing registrations when adding a tool.

---

## Design Principles

- Loader-driven architecture
- Configuration-first behaviour
- Reusable utility modules
- Explicit validation
- Structured execution pipelines
- Clear separation of responsibilities
- No tool-specific implementation inside the loader
- Safe execution and output handling
- Modular and extensible design

---

## Philosophy

The project favors:

- Explicit structure over magic
- Small, single-responsibility modules
- Deterministic execution
- Clear separation between loader and tool logic
- Configuration changes without unnecessary Python modifications

The goal is to provide a reusable automation framework where new tools can be introduced without rewriting the loader.
