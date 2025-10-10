# Integration Examples for Enterprise Security Rules

This directory contains examples of how to integrate the Enterprise Security Rules into various CI/CD systems and development workflows.

## GitHub Actions

### Basic Security Scan Workflow
File: `.github/workflows/security-scan.yml`

```yaml
name: Enterprise Security Scan
on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  security-scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.9'
      
      - name: Install Security Rules Client
        run: |
          curl -o security_rules_client.py \
            https://raw.githubusercontent.com/cmnorotsky/copilot-rules-demo/main/client/security_rules_client.py
          pip install requests pyyaml
      
      - name: Fetch and Run Security Rules
        env:
          SECURITY_RULES_API_URL: ${{ secrets.SECURITY_RULES_API_URL }}
        run: |
          # Fetch Semgrep rules
          curl -H "Accept: text/yaml" \
               "$SECURITY_RULES_API_URL/api/v1/semgrep/rules?format=yaml" \
               -o enterprise-rules.yaml
          
          # Install and run Semgrep
          pip install semgrep
          semgrep --config enterprise-rules.yaml --sarif --output semgrep-results.sarif .
      
      - name: Upload Security Results
        uses: github/codeql-action/upload-sarif@v2
        with:
          sarif_file: semgrep-results.sarif
        if: always()
      
      - name: Validate Changed Files
        run: |
          python security_rules_client.py --action validate-repository
```

## Jenkins Pipeline

### Declarative Pipeline
File: `Jenkinsfile`

```groovy
pipeline {
    agent any
    
    environment {
        SECURITY_RULES_API = credentials('security-rules-api-url')
        SECURITY_API_KEY = credentials('security-rules-api-key')
    }
    
    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }
        
        stage('Fetch Security Rules') {
            steps {
                script {
                    sh '''
                        curl -H "Authorization: Bearer ${SECURITY_API_KEY}" \
                             -H "Accept: text/yaml" \
                             "${SECURITY_RULES_API}/api/v1/export/rules?format=yaml" \
                             -o enterprise-security-rules.yaml
                    '''
                }
            }
        }
        
        stage('Security Scan') {
            parallel {
                stage('Semgrep Analysis') {
                    steps {
                        sh '''
                            pip install semgrep
                            semgrep --config enterprise-security-rules.yaml \
                                    --json --output semgrep-results.json .
                        '''
                    }
                    post {
                        always {
                            archiveArtifacts artifacts: 'semgrep-results.json', fingerprint: true
                        }
                    }
                }
                
                stage('Custom Validation') {
                    steps {
                        sh '''
                            curl -o security_client.py \
                                 "${SECURITY_RULES_API}/client/security_rules_client.py"
                            python security_client.py --action validate-repository
                        '''
                    }
                }
            }
        }
        
        stage('Quality Gate') {
            steps {
                script {
                    def results = readJSON file: 'semgrep-results.json'
                    def errorCount = results.results.findAll { it.extra.severity == 'ERROR' }.size()
                    
                    if (errorCount > 0) {
                        error "Security scan found ${errorCount} critical issues"
                    }
                }
            }
        }
    }
    
    post {
        always {
            publishHTML([
                allowMissing: false,
                alwaysLinkToLastBuild: true,
                keepAll: true,
                reportDir: '.',
                reportFiles: 'semgrep-results.json',
                reportName: 'Security Scan Results'
            ])
        }
    }
}
```

## Azure DevOps

### Pipeline YAML
File: `azure-pipelines.yml`

```yaml
trigger:
- main
- develop

pool:
  vmImage: ubuntu-latest

variables:
  securityRulesApiUrl: $(SECURITY_RULES_API_URL)

stages:
- stage: SecurityScan
  displayName: 'Enterprise Security Scan'
  jobs:
  - job: StaticAnalysis
    displayName: 'Static Security Analysis'
    steps:
    - task: UsePythonVersion@0
      inputs:
        versionSpec: '3.9'
        displayName: 'Use Python 3.9'
    
    - task: Bash@3
      displayName: 'Fetch Enterprise Security Rules'
      inputs:
        targetType: 'inline'
        script: |
          curl -H "Accept: text/yaml" \
               "$(securityRulesApiUrl)/api/v1/semgrep/rules?format=yaml" \
               -o $(Agent.TempDirectory)/enterprise-rules.yaml
    
    - task: Bash@3
      displayName: 'Install Security Tools'
      inputs:
        targetType: 'inline'
        script: |
          pip install semgrep requests pyyaml
    
    - task: Bash@3
      displayName: 'Run Security Analysis'
      inputs:
        targetType: 'inline'
        script: |
          semgrep --config $(Agent.TempDirectory)/enterprise-rules.yaml \
                  --sarif --output $(Agent.TempDirectory)/semgrep.sarif \
                  --json --output $(Agent.TempDirectory)/semgrep.json .
    
    - task: PublishTestResults@2
      displayName: 'Publish Security Results'
      inputs:
        testResultsFormat: 'JUnit'
        testResultsFiles: '$(Agent.TempDirectory)/semgrep.json'
        mergeTestResults: true
        testRunTitle: 'Enterprise Security Scan'
      condition: always()
    
    - task: Bash@3
      displayName: 'Validate Code Changes'
      inputs:
        targetType: 'inline'
        script: |
          curl -o security_client.py \
               "$(securityRulesApiUrl)/client/security_rules_client.py"
          python security_client.py --action validate-repository
```

## GitLab CI

### Pipeline Configuration
File: `.gitlab-ci.yml`

```yaml
stages:
  - security-scan
  - quality-gate

variables:
  SECURITY_RULES_API_URL: "https://your-security-api.com"

security-scan:
  stage: security-scan
  image: python:3.9
  script:
    - pip install semgrep requests pyyaml
    - |
      curl -H "Accept: text/yaml" \
           "$SECURITY_RULES_API_URL/api/v1/semgrep/rules?format=yaml" \
           -o enterprise-rules.yaml
    - semgrep --config enterprise-rules.yaml --sarif --output semgrep.sarif .
    - semgrep --config enterprise-rules.yaml --json --output semgrep.json .
  artifacts:
    reports:
      sast: semgrep.sarif
    paths:
      - semgrep.json
    expire_in: 1 week
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH

custom-validation:
  stage: security-scan
  image: python:3.9
  script:
    - pip install requests pyyaml
    - |
      curl -o security_client.py \
           "$SECURITY_RULES_API_URL/client/security_rules_client.py"
    - python security_client.py --action validate-repository
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"

quality-gate:
  stage: quality-gate
  image: python:3.9
  script:
    - |
      python3 << EOF
      import json
      with open('semgrep.json') as f:
          results = json.load(f)
      
      errors = [r for r in results.get('results', []) 
                if r.get('extra', {}).get('severity') == 'ERROR']
      
      if errors:
          print(f"❌ Found {len(errors)} critical security issues")
          for error in errors[:5]:  # Show first 5 errors
              print(f"  - {error['message']} in {error['path']}")
          exit(1)
      else:
          print("✅ No critical security issues found")
      EOF
  dependencies:
    - security-scan
```

## Docker Integration

### Dockerfile with Security Scanning
File: `Dockerfile.security`

```dockerfile
FROM python:3.9-slim as security-scanner

WORKDIR /app
COPY . .

# Install security tools
RUN pip install semgrep requests pyyaml

# Fetch and run security rules
ARG SECURITY_RULES_API_URL
RUN curl -H "Accept: text/yaml" \
         "${SECURITY_RULES_API_URL}/api/v1/semgrep/rules?format=yaml" \
         -o enterprise-rules.yaml

# Run security scan
RUN semgrep --config enterprise-rules.yaml . || exit 1

# Multi-stage build - only proceed if security scan passes
FROM python:3.9-slim as production

WORKDIR /app
COPY . .
RUN pip install -r requirements.txt

CMD ["python", "app.py"]
```

## Pre-commit Configuration

### Comprehensive Pre-commit Setup
File: `.pre-commit-config.yaml`

```yaml
repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.5.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-json
      - id: check-merge-conflict

  - repo: https://github.com/returntocorp/semgrep
    rev: 'v1.48.0'
    hooks:
      - id: semgrep
        args: 
          - '--config=auto'
          - '--error'
        additional_dependencies: ['requests']
        
  - repo: local
    hooks:
      - id: enterprise-security-validation
        name: Enterprise Security Rules Validation
        entry: python
        args: 
          - -c
          - |
            import sys, os, requests, json
            api_url = os.environ.get('SECURITY_RULES_API_URL', 'http://localhost:5000')
            
            # Validate staged files
            import subprocess
            result = subprocess.run(['git', 'diff', '--cached', '--name-only'], 
                                  capture_output=True, text=True)
            
            files = result.stdout.strip().split('\n') if result.stdout.strip() else []
            
            for file_path in files:
                if file_path.endswith(('.py', '.js', '.ts')):
                    try:
                        with open(file_path, 'r') as f:
                            code = f.read()
                        
                        # Determine language
                        lang = 'python' if file_path.endswith('.py') else 'javascript'
                        
                        # Validate via API
                        response = requests.post(f'{api_url}/api/v1/validate', 
                                               json={'code': code, 'language': lang, 'filename': file_path})
                        
                        if response.status_code == 200:
                            result = response.json()['data']
                            if not result['passed']:
                                print(f"❌ Security violations in {file_path}:")
                                for violation in result['violations']:
                                    print(f"  - {violation['message']}")
                                sys.exit(1)
                    except Exception as e:
                        print(f"Warning: Could not validate {file_path}: {e}")
            
            print("✅ All files passed enterprise security validation")
        language: system
        pass_filenames: false
        always_run: true
```

## VS Code Integration

### Workspace Settings
File: `.vscode/settings.json`

```json
{
  "semgrep.rules": [
    {
      "url": "https://your-security-api.com/api/v1/semgrep/rules?format=yaml"
    }
  ],
  "eslint.options": {
    "configFile": ".eslintrc.enterprise.json"
  },
  "python.linting.pylintEnabled": true,
  "python.linting.banditEnabled": true,
  "python.linting.banditArgs": ["--configfile", ".bandit.enterprise"],
  "security-rules.apiUrl": "https://your-security-api.com",
  "security-rules.validateOnSave": true,
  "security-rules.languages": ["python", "javascript", "typescript"]
}
```

### Tasks Configuration
File: `.vscode/tasks.json`

```json
{
  "version": "2.0.0",
  "tasks": [
    {
      "label": "Fetch Enterprise Security Rules",
      "type": "shell",
      "command": "curl",
      "args": [
        "-H", "Accept: text/yaml",
        "${config:security-rules.apiUrl}/api/v1/semgrep/rules?format=yaml",
        "-o", "enterprise-security-rules.yaml"
      ],
      "group": "build",
      "presentation": {
        "echo": true,
        "reveal": "always",
        "focus": false,
        "panel": "shared"
      }
    },
    {
      "label": "Run Enterprise Security Scan",
      "type": "shell",
      "command": "semgrep",
      "args": [
        "--config", "enterprise-security-rules.yaml",
        "."
      ],
      "group": "test",
      "dependsOn": "Fetch Enterprise Security Rules",
      "presentation": {
        "echo": true,
        "reveal": "always",
        "focus": false,
        "panel": "shared"
      }
    }
  ]
}
```

## Makefile Integration

### Project Makefile
File: `Makefile`

```makefile
.PHONY: security-scan security-setup security-validate

SECURITY_API_URL ?= http://localhost:5000
SEMGREP_RULES_FILE = enterprise-security-rules.yaml

security-setup:
	@echo "Setting up enterprise security rules..."
	pip install semgrep requests pyyaml
	curl -H "Accept: text/yaml" \
	     "$(SECURITY_API_URL)/api/v1/semgrep/rules?format=yaml" \
	     -o $(SEMGREP_RULES_FILE)

security-scan: security-setup
	@echo "Running enterprise security scan..."
	semgrep --config $(SEMGREP_RULES_FILE) \
	        --sarif --output security-results.sarif \
	        --json --output security-results.json .

security-validate:
	@echo "Validating code against enterprise security rules..."
	curl -o security_client.py "$(SECURITY_API_URL)/client/security_rules_client.py"
	python security_client.py --action validate-repository

# Integration with existing targets
test: security-scan
	pytest tests/

build: security-validate
	docker build -t myapp .

deploy: security-scan
	@echo "Deploying with security validation..."
	# Your deployment commands here
```

## Usage Examples

### Quick Integration Script
File: `scripts/setup-security.sh`

```bash
#!/bin/bash
set -e

SECURITY_API_URL="${SECURITY_RULES_API_URL:-http://localhost:5000}"

echo "🔒 Setting up Enterprise Security Rules integration..."

# Download client library
curl -o security_rules_client.py "$SECURITY_API_URL/client/security_rules_client.py"

# Setup pre-commit hooks
python security_rules_client.py --action setup-pre-commit

# Setup GitHub workflow (if in GitHub repo)
if [ -d ".git" ] && git remote -v | grep -q github; then
    python security_rules_client.py --action setup-github-workflow
fi

# Fetch initial rules
curl -H "Accept: text/yaml" \
     "$SECURITY_API_URL/api/v1/semgrep/rules?format=yaml" \
     -o .security/enterprise-rules.yaml

echo "✅ Enterprise Security Rules integration complete!"
echo "📝 Don't forget to:"
echo "   1. Set SECURITY_RULES_API_URL in your CI/CD environment"
echo "   2. Add security scan step to your pipeline"
echo "   3. Run 'pre-commit install' to activate hooks"
```

These integration examples provide comprehensive coverage for most CI/CD systems and development workflows. Teams can choose the appropriate integration method based on their existing infrastructure and requirements.