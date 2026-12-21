#!/bin/bash
# Installs Docker, Jenkins, kubectl and Minikube on an Ubuntu 24.04 EC2 instance.
# It also installs the Jenkins plugins and creates the pipeline job.
# Usage: sudo ./setup-ec2.sh
set -euo pipefail
cd "$(dirname "$0")"
export DEBIAN_FRONTEND=noninteractive

apt-get update
apt-get install -y ca-certificates curl git fontconfig openjdk-21-jre-headless docker.io docker-compose-v2 docker-buildx

curl -fsSL https://pkg.jenkins.io/debian-stable/jenkins.io-2026.key -o /etc/apt/keyrings/jenkins.asc
echo "deb [signed-by=/etc/apt/keyrings/jenkins.asc] https://pkg.jenkins.io/debian-stable binary/" \
    > /etc/apt/sources.list.d/jenkins.list
apt-get update
apt-get install -y jenkins
usermod -aG docker jenkins

curl -fsSL "https://dl.k8s.io/release/v1.31.0/bin/linux/amd64/kubectl" -o /usr/local/bin/kubectl
curl -fsSL https://github.com/kubernetes/minikube/releases/download/v1.34.0/minikube-linux-amd64 -o /usr/local/bin/minikube
chmod +x /usr/local/bin/kubectl /usr/local/bin/minikube

curl -fsSL https://github.com/jenkinsci/plugin-installation-manager-tool/releases/download/2.13.2/jenkins-plugin-manager-2.13.2.jar -o /tmp/plugin-manager.jar
java -jar /tmp/plugin-manager.jar --war /usr/share/java/jenkins.war --plugin-download-directory /var/lib/jenkins/plugins \
    --plugins git github workflow-aggregator docker-workflow junit pipeline-stage-view
install -D jenkins-job.xml /var/lib/jenkins/jobs/devops-shop/config.xml
chown -R jenkins:jenkins /var/lib/jenkins

systemctl restart jenkins # picks up the docker group
echo "Jenkins is on port 8080. Initial password: sudo cat /var/lib/jenkins/secrets/initialAdminPassword"
