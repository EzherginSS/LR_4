pipeline {
    agent any

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Install Dependencies') {
            steps {
                sh 'pip install -r requirements.txt'
            }
        }

        stage('Linting') {
            steps {
                sh 'pylint --fail-under=5.0 src/*.py'
            }
        }

        stage('Test') {
            steps {
                sh 'pytest tests/ -v'
            }
        }

        stage('Build Image') {
            steps {
                sh "docker build -t cdap-demand-forecast:${BUILD_NUMBER} ."
            }
        }

        stage('Train Model') {
            steps {
                sh 'python -m src.train_model'
                archiveArtifacts artifacts: 'model.pkl', fingerprint: true
            }
        }
    }

    post {
        always {
            echo 'Pipeline завершен'
        }
        success {
            echo 'Все стадии пройдены успешно'
        }
        failure {
            echo 'Что-то пошло не так'
        }
    }
}
