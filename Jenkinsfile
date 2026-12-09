
pipeline {
    agent any

    stages {
        stage('Checkout') {
            steps {
                git branch: 'main',
                    url: 'https://github.com/prasanna-708/enterprise-devops-automation.git'
            }
        }

        stage('Build Docker Image') {
            steps {
                sh 'docker build -t enterprise-monitoring-app:v2 .'
            }
        }

        stage('Deploy Application') {
            steps {
                sh '''
                    docker rm -f enterprise-monitoring-ci || true
                    docker run -d \
                      --name enterprise-monitoring-ci \
                      -p 5001:5000 \
                      enterprise-monitoring-app:v2
                '''
            }
        }

        stage('Health Check') {
            steps {
                sh '''
                    for i in $(seq 1 10); do
                        if curl -fsS http://localhost:5001/health; then
                            exit 0
                        fi
                        sleep 3
                    done
                    echo "Health check failed"
                    exit 1
                '''
            }
        }
    }
}
