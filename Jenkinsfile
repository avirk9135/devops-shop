pipeline {
    agent any

    parameters {
        string(name: 'DOCKERHUB_USER', defaultValue: 'avirk9135', description: 'DockerHub account that stores the images')
        string(name: 'CLEANUP_DELAY_MINUTES', defaultValue: '30', description: 'Time to inspect the deployment before it is removed')
    }

    triggers {
        githubPush()
    }

    options {
        skipDefaultCheckout()
        // A new push cancels a build that is waiting for cleanup and updates the running application.
        disableConcurrentBuilds(abortPrevious: true)
    }

    environment {
        SERVICES = 'products orders frontend'
        IMAGE = "${params.DOCKERHUB_USER}/shop"
        TAG = "${env.BUILD_NUMBER}"
    }

    stages {
        stage('Code Fetch') {
            steps {
                script {
                    def git = checkout scm
                    echo "Repository: ${git.GIT_URL}"
                    echo "Branch: ${git.GIT_BRANCH}"
                    echo "Checkout successful at commit ${git.GIT_COMMIT}"
                }
                sh 'rm -rf reports && mkdir -p reports'
            }
        }

        stage('Code Build') {
            agent {
                docker { image 'python:3.12-slim'; reuseNode true }
            }
            steps {
                sh '''
                    for service in $SERVICES; do
                        python -m venv --clear $service/.venv
                        $service/.venv/bin/pip install --no-cache-dir -q -r $service/requirements.txt
                        python -m py_compile $service/app.py
                    done
                '''
            }
        }

        stage('Unit Tests') {
            agent {
                docker { image 'python:3.12-slim'; reuseNode true }
            }
            steps {
                sh '''
                    for service in $SERVICES; do
                        (cd $service && .venv/bin/python -m pytest -o junit_suite_name=$service --junitxml=../reports/unit-$service.xml)
                    done
                '''
            }
            post {
                always { junit 'reports/unit-*.xml' }
            }
        }

        stage('Docker Images') {
            steps {
                script {
                    docker.withRegistry('', 'dockerhub') {
                        env.SERVICES.split().each { service ->
                            def image = docker.build("${env.IMAGE}-${service}:${env.TAG}", "--build-arg VERSION=${env.TAG} ${service}")
                            image.push()
                            image.push('latest')
                        }
                    }
                }
            }
        }

        stage('Functional Tests') {
            steps {
                sh 'docker compose up -d --wait'
                script {
                    docker.image('python:3.12-slim').inside('--network shop-test -e SELENIUM_URL=http://selenium:4444 -e APP_URL=http://frontend:5000') {
                        sh '''
                            python -m venv --clear tests/.venv
                            tests/.venv/bin/pip install --no-cache-dir -q -r tests/requirements.txt
                            tests/.venv/bin/python -m pytest tests -o junit_suite_name=functional --junitxml=reports/functional.xml
                        '''
                    }
                }
            }
            post {
                always {
                    junit allowEmptyResults: true, testResults: 'reports/functional.xml'
                    archiveArtifacts allowEmptyArchive: true, artifacts: 'reports/**'
                    sh 'docker compose down -v'
                }
            }
        }

        stage('Kubernetes Deployment') {
            steps {
                sh '''
                    scripts/start-minikube.sh
                    kubectl kustomize k8s/app \
                        | sed "s|DOCKERHUB_USER/shop|$IMAGE|; s|IMAGE_TAG|$TAG|" \
                        | kubectl apply -f -
                    for name in db $SERVICES; do
                        kubectl -n shop rollout status deployment/$name --timeout=300s
                    done
                    scripts/verify.sh
                '''
            }
        }

        stage('Prometheus and Grafana') {
            steps {
                sh '''
                    kubectl apply -k k8s/monitoring
                    for name in prometheus kube-state-metrics grafana; do
                        kubectl -n monitoring rollout status deployment/$name --timeout=300s
                    done
                '''
            }
        }

        stage('Cleanup') {
            steps {
                echo "Application on port 30080, Grafana on 30030, Prometheus on 30090. Cleanup starts in ${params.CLEANUP_DELAY_MINUTES} minutes."
                sleep time: params.CLEANUP_DELAY_MINUTES.toInteger(), unit: 'MINUTES'
                sh 'scripts/cleanup.sh'
            }
        }
    }
}
