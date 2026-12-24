#!/bin/bash
BASE=~/workspace/real2sim-yardstick/results/simfoundry_retry
LOG=/workspace/logs/fix_install_20261223T234811Z.log
for i in $(seq 1 90); do
  TS=$(date -u +%Y%m%dT%H%M%SZ)
  echo "$(date -u +%FT%TZ) poll_fix2 $i" >> $BASE/heartbeat.txt
  ~/workspace/real2sim-yardstick/results/simfoundry_retry/pod_ssh.sh "date -u; ps aux | grep -E 'fix_install|install_everything|install_hunyuan|install_any6d|install_da3' | grep -v grep; echo ---TAIL---; tail -n 40 $LOG; echo ---DF---; df -h /workspace | tail -1; ls /workspace/miniforge3/envs/" > $BASE/logs/pollfix_${TS}.txt 2>&1
  ~/workspace/real2sim-yardstick/results/simfoundry_retry/pod_ssh.sh "cat $LOG" > $BASE/logs/fix_install_20261223T234811Z.log 2>/dev/null
  grep -E ">>>|_EXIT=|FIX_INSTALL_DONE" $BASE/logs/fix_install_20261223T234811Z.log | tail -3
  if grep -q FIX_INSTALL_DONE $BASE/logs/pollfix_${TS}.txt; then echo FIX_DONE_DETECTED; break; fi
  if ! grep -q fix_install $BASE/logs/pollfix_${TS}.txt; then echo FIX_PROCESS_GONE; break; fi
  sleep 240
done
echo POLL_FIX_END $(date -u +%FT%TZ)
