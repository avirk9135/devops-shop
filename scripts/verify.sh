#!/bin/bash
# Checks that every service answers, from inside the cluster and from outside.
set -euo pipefail

for service in products orders frontend; do
    kubectl -n shop exec deployment/frontend -- \
        python -c "from urllib.request import urlopen; print('$service', urlopen('http://$service:5000/health').read().decode().strip())"
done
curl -fsS --retry 5 --retry-all-errors http://localhost:30080/ | grep Version
kubectl -n shop get deployments,pods,services,hpa,pvc
