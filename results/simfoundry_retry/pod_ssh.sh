#!/bin/bash
exec ssh -o StrictHostKeyChecking=no -o ConnectTimeout=30 -o ServerAliveInterval=30 -o ProxyCommand="python3 ~/workspace/real2sim-yardstick/results/simfoundry_retry/proxy_connect_fixed.py %h %p" -i ~/.ssh/id_ed25519 -p 22027 root@69.30.85.200 "$@"
