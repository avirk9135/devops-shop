#!/bin/bash
# Runs Locust against the shop and records replicas and CPU every 5 seconds.
# Usage: ./load-test.sh <name> <users> <seconds>
set -euo pipefail
cd "$(dirname "$0")/.."
name=$1 users=$2 seconds=$3
mkdir -p results

docker run --rm --network host -v "$PWD/loadtest:/mnt:ro" locustio/locust:2.31.3 \
    -f /mnt/locustfile.py --host http://localhost:30080 --headless --only-summary \
    --users "$users" --spawn-rate "$(((users + 29) / 30))" --run-time "${seconds}s" > "results/$name.txt" 2>&1 &
locust=$!

echo "time,frontend_cpu,frontend_replicas,products_cpu,products_replicas" > "results/$name.csv"
start=$SECONDS
while kill -0 $locust 2> /dev/null; do
    kubectl -n shop get hpa frontend products --no-headers -o \
        custom-columns=C:.status.currentMetrics[0].resource.current.averageUtilization,R:.status.currentReplicas \
        | xargs | tr ' ' ',' | sed "s/^/$((SECONDS - start)),/" | tee -a "results/$name.csv"
    sleep 5
done
wait $locust || true # Locust exits with 1 if any request failed; the summary shows how many
cat "results/$name.txt"
