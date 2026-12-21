#!/bin/bash
# Fault tolerance demo: kills one frontend pod and shows Kubernetes replacing it.
"$(dirname "$0")/watch-availability.sh" 40 &
sleep 5
pod=$(kubectl -n shop get pods -l app=frontend -o jsonpath='{.items[0].metadata.name}')
echo "$(date +%T) killing $pod"
kubectl -n shop delete pod "$pod" --grace-period=0 --force 2> /dev/null
for _ in 1 2 3 4 5; do
    date +%T
    kubectl -n shop get pods -l app=frontend
    sleep 3
done
wait
