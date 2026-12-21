#!/bin/bash
# Removes the application, the monitoring stack and all local application images.
set -euo pipefail

kubectl delete -k k8s/monitoring --ignore-not-found
kubectl delete -k k8s/app --ignore-not-found
minikube ssh -- sudo rm -rf /data/shop-db < /dev/null

docker compose down -v
docker images --quiet --filter "reference=$IMAGE-*" | sort -u | xargs --no-run-if-empty docker rmi --force
