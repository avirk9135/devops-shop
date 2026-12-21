# DevOps Shop

A small shop made of three Flask microservices and PostgreSQL, delivered by Jenkins to Kubernetes and monitored with Prometheus and Grafana.

```
browser -> frontend -> products -> PostgreSQL
                   \-> orders  -> PostgreSQL
                          \-> products (reserves stock)
```

| Path | Purpose |
|---|---|
| `products/`, `orders/`, `frontend/` | One microservice each: code, unit tests, Dockerfile |
| `tests/` | Selenium functional tests |
| `docker-compose.yml` | Temporary environment for the functional tests |
| `Jenkinsfile` | The CI/CD pipeline |
| `k8s/app/` | Deployments, Services, PV, PVC and HPA |
| `k8s/monitoring/` | Prometheus, kube-state-metrics and Grafana |
| `loadtest/`, `scripts/` | Load test, demos, server setup and cleanup |

## Setup

1. On an Ubuntu 24.04 EC2 instance (2 vCPU, 8 GB RAM), clone this repository and run `sudo scripts/setup-ec2.sh`.
2. Open port 8080, finish the Jenkins setup wizard, and add a username/password credential with the ID `dockerhub` (a DockerHub access token).
3. In GitHub, add a webhook to `http://<server>:8080/github-webhook/` for push events.
4. Push a commit. The shop appears on port 30080, Grafana on 30030 and Prometheus on 30090.

## Demos

Run these as the `jenkins` user while the pipeline waits in its Cleanup stage:

```bash
scripts/kill-pod.sh              # fault tolerance
scripts/watch-availability.sh    # run during a rolling update
scripts/evaluate.sh              # load tests with and without scaling
```
