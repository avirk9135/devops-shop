#!/bin/bash
# Starts the cluster if it is not already running and publishes the NodePorts on the EC2 host.
set -euo pipefail

if ! minikube status > /dev/null 2>&1; then
    minikube start --driver=docker --container-runtime=containerd --kubernetes-version=v1.31.0 \
        --memory=4g --ports=30080:30080,30030:30030,30090:30090
fi
minikube addons enable metrics-server # the HPA reads CPU usage from it
