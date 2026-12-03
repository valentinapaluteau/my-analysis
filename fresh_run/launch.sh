#!/bin/bash
# Resume the fresh-session extraction (run A) and stop it if the model server dies.
# The extraction script itself is untouched: this is only a launcher + watchdog.
# Log: fresh_run/run.log (appended), watchdog decisions: fresh_run/watchdog.log
set -u
cd "$(dirname "$0")"

../.venv/bin/python src/02_extract.py --execute >> run.log 2>&1 &
echo $! > run.pid
echo "$(date -u +%FT%TZ) launch: pid $(cat run.pid)" >> watchdog.log

fails=0
while kill -0 "$(cat run.pid)" 2>/dev/null; do
  if curl -s -m 5 http://localhost:11434/api/version >/dev/null 2>&1; then
    fails=0
  else
    fails=$((fails + 1))
  fi
  if [ "$fails" -ge 6 ]; then
    echo "$(date -u +%FT%TZ) watchdog: server unreachable on 6 checks (~3 min) -> stopping pid $(cat run.pid)" >> watchdog.log
    kill "$(cat run.pid)" 2>/dev/null
    sleep 2
    kill -9 "$(cat run.pid)" 2>/dev/null
    break
  fi
  sleep 30
done
wait 2>/dev/null
echo "$(date -u +%FT%TZ) end: pid $(cat run.pid) gone" >> watchdog.log
