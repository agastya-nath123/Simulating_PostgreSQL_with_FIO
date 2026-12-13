# CSL559 Lab 10: Simulating PostgreSQL Storage Workloads with FIO

Database studied: **PostgreSQL 16** (reference design; FIO approximates its storage I/O patterns, PostgreSQL itself is not run).

## Contents

| File or folder | Contents |
| --- | --- |
| `report.pdf` | The report |
| `run_all.sh` | Generates the job files and runs every case 3 times |
| `jobs/` | 12 `.fio` job files, one per case and queue depth |
| `results/` | 36 raw JSON outputs (`caseX_qdN_runR.json`) |
| `parse_results.py` | Summarises the JSON into `results.csv` |
| `results.csv` | Mean and standard deviation per case |
| `environment.txt` | FIO version, kernel, OS, CPU, memory, filesystem |

## Workloads

| Case | rw | bs | Read mix | Queue depths | PostgreSQL pattern |
| --- | --- | --- | --- | --- | --- |
| A | randread | 4k | 100% | 1, 8, 32 | Index point lookups |
| B | randrw | 4k | 70% | 1, 8, 32 | Normal OLTP mix |
| C | randrw | 8k | 30% | 1, 8, 32 | Update-heavy / checkpoint flushes |
| D | read | 256k | 100% | 1, 8, 32 | Sequential scans and backups |

Fixed settings: `ioengine=libaio`, `direct=1`, `size=1g`, `runtime=45`, `time_based=1`,
`ramp_time=5`, `numjobs=1`, `percentile_list=50:95:99`.

## How to run

Requirements: Linux, fio (tested with fio-3.36), Python 3, about 2 GiB of free disk space.

```bash
sudo apt update && sudo apt install fio -y
bash run_all.sh            # about 30 minutes; writes to ~/fio-lab
python3 parse_results.py   # prints a summary table and writes ~/fio-lab/results.csv
```

Optional environment variables for `run_all.sh`:

- `LAB=/path/to/dir` to change the lab directory (default `~/fio-lab`)
- `ENGINE=io_uring` to change the I/O engine (default `libaio`)
- `REPS=5` to change the number of repetitions (default 3)

To repeat a single run:

```bash
fio jobs/caseA_qd32.fio --output=caseA_qd32.json --output-format=json
```

## Safety

All tests use an ordinary file, `~/fio-lab/db-test.bin`. No raw device is touched.
Delete the test file afterwards with `rm ~/fio-lab/db-test.bin`.

## Test environment

- KVM virtual machine, 120 vCPUs (Intel Xeon Icelake), 125 GiB RAM
- Ubuntu 24.04.4 LTS, Linux 6.8.0-136-generic
- fio-3.36
- ext4 on virtio disk `/dev/vda4` (247 GiB, 96% full)
- Runs performed on 14 November 2026
