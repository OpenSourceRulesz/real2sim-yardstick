#!/bin/bash
BASE=~/workspace/real2sim-yardstick/results/simfoundry_retry
for i in $(seq 1 90); do
  TS=$(date -u +%Y%m%dT%H%M%SZ)
  echo "$(date -u +%FT%TZ) poll_pipeline $i" >> $BASE/heartbeat.txt
  LOG=$($BASE/pod_ssh.sh 'cat /workspace/logs/pipeline_log_path.txt' 2>/dev/null)
  $BASE/pod_ssh.sh "date -u; ps aux | grep -E 'run_pipeline|A_reconstruction|stages/' | grep -v grep | head -20; echo ---TAIL---; tail -n 60 $LOG; echo ---DF---; df -h /workspace | tail -1; ls /workspace/SimFoundry/Data/desk_yardstick_retry/ 2>/dev/null; cat /workspace/SimFoundry/Data/desk_yardstick_retry/pipeline_timing.log 2>/dev/null" > $BASE/logs/pollpipe_${TS}.txt 2>&1
  $BASE/pod_ssh.sh "cat $LOG" > $BASE/logs/$(basename $LOG) 2>/dev/null
  grep -E "Stage|PIPELINE_" $BASE/logs/pollpipe_${TS}.txt | tail -5
  if grep -q PIPELINE_DONE $BASE/logs/pollpipe_${TS}.txt; then echo PIPELINE_DONE_DETECTED; break; fi
  if ! grep -q run_pipeline $BASE/logs/pollpipe_${TS}.txt; then echo PIPELINE_PROCESS_GONE; break; fi
  sleep 240
done
echo POLL_PIPE_END $(date -u +%FT%TZ)
