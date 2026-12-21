#!/bin/bash
# Performance evaluation: normal load, heavy load without scaling, heavy load with scaling.
# Usage: ./evaluate.sh [heavy users]
set -euo pipefail
cd "$(dirname "$0")"
users=${1:-100}

max_replicas() {
    for name in frontend products; do
        kubectl -n shop patch hpa $name -p "{\"spec\": {\"maxReplicas\": $1}}"
    done
}

./load-test.sh 1-normal 10 90
max_replicas 2 # pins both services at their minimum
./load-test.sh 2-heavy-without-scaling "$users" 150
max_replicas 4
./load-test.sh 3-heavy-with-scaling "$users" 240
