# Operating System Kernel Simulator

[![Tests](https://github.com/Ykpern/kernel-simulator/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/kernel-simulator/actions/workflows/tests.yml)

Scheduling is one aspect of a kernel that can be modelled without emulating a machine. This project concentrates on runnable processes, CPU slices and accounting.

## How it works

The core kernel model stores process bursts and advances simulated ticks, reporting execution and completion. The independent accounting module rotates a queue each tick, records context switches and derives per-process waiting time from completion minus burst length.

### Round-robin process accounting

The independent accounting simulation rotates runnable processes by one tick and calculates completion, waiting and switch counts.

```mermaid
flowchart TD
    A["Process bursts and simulation tick limit"] --> B["Initialize runnable queue"]
    B --> C{"Ticks remaining?"}
    C -->|No| K["Calculate wait for completed processes"]
    C -->|Yes| D{"Runnable queue empty?"}
    D -->|Yes| E["Append idle tick"]
    E --> C
    D -->|No| F["Pop next process"]
    F --> G["Check context switch and execute one unit"]
    G --> H{"Process finished?"}
    H -->|Yes| I["Record completion tick"]
    H -->|No| J["Requeue process"]
    I --> C
    J --> C
    K --> L["Execution timeline, switches and idle ticks"]
```

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/kernel-simulator.git
cd kernel-simulator
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`processes` supplies names and positive bursts; `ticks` limits the run.

| Field | Shape in the fixture |
| --- | --- |
| `ticks` | integer |
| `processes` | array (2 items; object) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "ticks": 6,
  "processes": [
    {
      "name": "a",
      "burst": 3
    },
    {
      "name": "b",
      "burst": 2
    }
  ]
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `utilization` | Core CPU utilization | `0.8333` |
| `engineering_analysis.context_switches` | Switches between successive executing processes | `4` |
| `engineering_analysis.idle_ticks` | Independent idle tick count | `1` |

The `engineering_analysis` section comes from `process_accounting.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Run a short and long process together for more ticks than their total burst; inspect idle time and context switches.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`process_kernel.py`](process_kernel.py) | Replay kernel process execution. |
| [`kernel_replay.py`](kernel_replay.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`process_accounting.py`](process_accounting.py) | Calculate round-robin accounting. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

The scenario and `process_accounting.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_process_accounting.py`](test_process_accounting.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['idle_ticks'], 1)
self.assertEqual(len(report['completion']), 2)
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_process_kernel.py
python test_kernel_replay.py
python test_server.py
python test_process_accounting.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

No memory protection, device drivers, system calls or actual operating-system kernel is implemented.
