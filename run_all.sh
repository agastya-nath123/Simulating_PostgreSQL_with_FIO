#!/usr/bin/env bash
# CSL559 Lab 10 - FIO database workload simulation (PostgreSQL-style profiles)
# Generates one .fio job file per case/queue depth, runs each 3 times,
# and saves JSON output. Total time: 36 runs x ~50 s = ~30 minutes.
set -euo pipefail

LAB="${LAB:-$HOME/fio-lab}"        # lab directory (keep it off /mnt/c on WSL)
ENGINE="${ENGINE:-libaio}"         # change to io_uring or psync if libaio fails
REPS="${REPS:-3}"
TESTFILE="$LAB/db-test.bin"

mkdir -p "$LAB/jobs" "$LAB/results"

# Record the environment for the reproducibility section
{
  echo "== date ==";        date
  echo "== fio ==";         fio --version
  echo "== kernel ==";      uname -a
  echo "== os ==";          cat /etc/os-release 2>/dev/null || true
  echo "== cpu ==";         lscpu 2>/dev/null | head -n 20 || true
  echo "== memory ==";      free -h 2>/dev/null || true
  echo "== filesystem ==";  df -hT "$LAB"
} > "$LAB/environment.txt"

# name  rw        bs    read-mix
CASES=(
  "A randread 4k   100"
  "B randrw   4k   70"
  "C randrw   8k   30"
  "D read     256k 100"
)

for c in "${CASES[@]}"; do
  read -r name rw bs mix <<< "$c"
  for qd in 1 8 32; do
    job="$LAB/jobs/case${name}_qd${qd}.fio"
    {
      echo "[global]"
      echo "ioengine=$ENGINE"
      echo "direct=1"
      echo "size=1g"
      echo "runtime=45"
      echo "time_based=1"
      echo "ramp_time=5"
      echo "group_reporting=1"
      echo "filename=$TESTFILE"
      echo "percentile_list=50:95:99"
      echo
      echo "[case${name}-qd${qd}]"
      echo "rw=$rw"
      echo "bs=$bs"
      if [ "$rw" = "randrw" ]; then echo "rwmixread=$mix"; fi
      echo "iodepth=$qd"
      echo "numjobs=1"
    } > "$job"

    for rep in $(seq 1 "$REPS"); do
      out="$LAB/results/case${name}_qd${qd}_run${rep}.json"
      echo ">>> Case $name  qd=$qd  run $rep/$REPS"
      fio "$job" --output="$out" --output-format=json
    done
  done
done

echo "Done. Job files: $LAB/jobs   JSON results: $LAB/results"
echo "Next: python3 parse_results.py"
