# Operating System Kernel Simulator

Scheduling is one aspect of a kernel that can be modelled without emulating a machine. This project concentrates on runnable processes, CPU slices and accounting.

[![Tests](https://github.com/Ykpern/kernel-simulator/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/kernel-simulator/actions/workflows/tests.yml)

## Accounting is defined by the dispatch policy

The core kernel model stores process bursts and advances simulated ticks, reporting execution and completion. The independent accounting module rotates a queue each tick, records context switches and derives per-process waiting time from completion minus burst length.

Context switches follow transitions between selected processes in the simulation. The model counts waiting and idle periods, but lacks memory management, interrupts and physical CPU behavior.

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

### Source paths

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`process_kernel.py`](process_kernel.py) | Replay kernel process execution | `Kernel` |
| [`kernel_replay.py`](kernel_replay.py) | Completion and switch report (scenario orchestration) | `base_run`, `run` |
| [`process_accounting.py`](process_accounting.py) | Calculate round-robin accounting | `analyze` |

## Five busy ticks within a six-tick replay

Two processes need three and two ticks. The measured utilization is 5/6, and the independent round-robin accounting reports four context switches and one idle tick.

`processes` supplies names and positive bursts; `ticks` limits the run.

Input from [`examples/scenario.json`](examples/scenario.json):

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

| Measurement | Result | Report field |
| --- | --- | --- |
| Core CPU utilization | `0.8333` | `utilization` |
| Switches between successive executing processes | `4` | `engineering_analysis.context_switches` |
| Independent idle tick count | `1` | `engineering_analysis.idle_ticks` |

## Reproduce the simulation

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/kernel-simulator.git
cd kernel-simulator
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Explore a different input

Run a short and long process together for more ticks than their total burst; inspect idle time and context switches.

## Model assumptions and limits

No memory protection, device drivers, system calls or actual operating-system kernel is implemented.

## Algorithm verification

[`test_process_accounting.py`](test_process_accounting.py) checks the sample invariants, including:

```python
self.assertEqual(report['idle_ticks'], 1)
self.assertEqual(len(report['completion']), 2)
```

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_process_kernel.py
python test_kernel_replay.py
python test_server.py
python test_process_accounting.py
python test_client.py
python test_batch_runner.py
```

<details>
<summary>Interactive replay — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>
