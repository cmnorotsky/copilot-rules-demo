#!/usr/bin/env groovy
/**
 * Enterprise Security Pipeline for Jenkins
 * 
 * This Jenkinsfile implements comprehensive security scanning using enterprise security rules.
 * It can be used as a template for any application repository.
 * 
 * Prerequisites:
 * - Jenkins with Docker support
 * - Security Rules API endpoint configured
 * - Required credentials configured in Jenkins
 */

pipeline {
    agent any
    
    // Pipeline options
    options {
        buildDiscarder(logRotator(numToKeepStr: '10'))
        timeout(time: 30, unit: 'MINUTES')
        timestamps()
        ansiColor('xterm')
    }
    
    // Environment variables
    environment {
        // Enterprise Security API Configuration
        SECURITY_RULES_API_URL = credentials('security-rules-api-url')
        SECURITY_RULES_API_KEY = credentials('security-rules-api-key')
        
        // Scan configuration
        SCAN_LEVEL = "${params.SCAN_LEVEL ?: 'full'}"
        LANGUAGES = "${params.LANGUAGES ?: 'python,javascript,terraform'}"
        
        // Tool versions
        SEMGREP_VERSION = '1.48.0'
        PYTHON_VERSION = '3.11'
        NODE_VERSION = '18'
        
        // Output directories
        SECURITY_RESULTS = 'security-results'
        REPORTS_DIR = 'reports'
    }
    
    // Build parameters
    parameters {
        choice(
            name: 'SCAN_LEVEL',
            choices: ['full', 'quick', 'audit'],
            description: 'Security scan level'
        )
        string(
            name: 'LANGUAGES',
            defaultValue: 'python,javascript,terraform',
            description: 'Comma-separated list of languages to scan'
        )
        booleanParam(
            name: 'FORCE_FULL_SCAN',
            defaultValue: false,
            description: 'Force full repository scan (ignore incremental)'
        )
        booleanParam(
            name: 'SKIP_DEPENDENCY_SCAN',
            defaultValue: false,
            description: 'Skip dependency vulnerability scanning'
        )
    }
    
    // Pipeline stages
    stages {
        
        stage('🔧 Setup & Validation') {
            parallel {
                stage('Validate API Connectivity') {
                    steps {
                        script {
                            echo "🌐 Checking Enterprise Security API connectivity..."
                            
                            try {
                                def response = sh(
                                    script: "curl -f --max-time 10 ${SECURITY_RULES_API_URL}/health",
                                    returnStatus: true
                                )
                                
                                if (response == 0) {
                                    env.API_AVAILABLE = 'true'
                                    echo "✅ Enterprise Security API is available"
                                } else {
                                    env.API_AVAILABLE = 'false'
                                    echo "⚠️  Enterprise Security API is not available"
                                }
                            } catch (Exception e) {
                                env.API_AVAILABLE = 'false'
                                echo "❌ Failed to connect to Enterprise Security API: ${e.getMessage()}"
                            }
                        }
                    }
                }
                
                stage('Setup Environment') {
                    steps {
                        echo "🔨 Setting up security scanning environment..."
                        
                        // Create necessary directories
                        sh """
                            mkdir -p ${SECURITY_RESULTS}
                            mkdir -p ${REPORTS_DIR}
                            mkdir -p .security-cache
                        """
                        
                        // Install Python tools
                        sh """
                            python${PYTHON_VERSION} -m pip install --upgrade pip
                            pip install semgrep==${SEMGREP_VERSION} bandit safety requests pyyaml
                        """
                        
                        // Install Node.js tools (if needed)
                        script {
                            if (env.LANGUAGES.contains('javascript')) {
                                sh """
                                    npm install -g eslint@latest
                                    npm install -g eslint-plugin-security@latest
                                """
                            }
                        }
                    }
                }
            }
        }
        
        stage('📥 Fetch Security Rules') {
            steps {
                script {
                    echo "📥 Fetching enterprise security rules..."
                    
                    if (env.API_AVAILABLE == 'true') {
                        // Fetch latest rules from API
                        sh """
                            echo "Fetching Semgrep rules..."
                            curl -H "Authorization: Bearer ${SECURITY_RULES_API_KEY}" \\
                                 -H "Accept: text/yaml" \\
                                 "${SECURITY_RULES_API_URL}/api/v1/semgrep/rules?format=yaml" \\
                                 -o .security-cache/semgrep-rules.yaml
                            
                            echo "Fetching language-specific configurations..."
                            for lang in \$(echo ${LANGUAGES} | tr ',' ' '); do
                                curl -H "Authorization: Bearer ${SECURITY_RULES_API_KEY}" \\
                                     "${SECURITY_RULES_API_URL}/api/v1/linting/config/\${lang}" \\
                                     -o ".security-cache/\${lang}-config.json" || true
                            done
                            
                            echo "Downloading enterprise security client..."
                            curl -H "Authorization: Bearer ${SECURITY_RULES_API_KEY}" \\
                                 "${SECURITY_RULES_API_URL}/client/security_rules_client.py" \\
                                 -o .security-cache/security_rules_client.py
                        """
                    } else {
                        // Use cached rules or fail gracefully
                        echo "⚠️  API unavailable, checking for cached rules..."
                        sh """
                            if [[ ! -f .security-cache/semgrep-rules.yaml ]]; then
                                echo "❌ No cached security rules found and API is unavailable!"
                                echo "Creating minimal fallback rules..."
                                cat > .security-cache/semgrep-rules.yaml << 'EOF'
rules:
  - id: hardcoded-password
    patterns:
      - pattern: 'password = "..."'
    message: "Hardcoded password detected"
    severity: ERROR
    languages: [python, javascript]
EOF
                            fi
                        """
                    }
                    
                    // Validate rules file
                    sh """
                        if [[ -f .security-cache/semgrep-rules.yaml ]]; then
                            echo "✅ Security rules loaded successfully"
                            wc -l .security-cache/semgrep-rules.yaml
                        else
                            echo "❌ Failed to load security rules!"
                            exit 1
                        fi
                    """
                }
            }
        }
        
        stage('🔍 Security Analysis') {
            parallel {
                stage('Semgrep Static Analysis') {
                    steps {
                        echo "🔍 Running Semgrep security analysis..."
                        
                        script {
                            // Determine scan scope
                            def scanTarget = "."
                            if (env.CHANGE_ID && !params.FORCE_FULL_SCAN) {
                                echo "📋 PR detected - scanning changed files only"
                                
                                // Get changed files for PR builds
                                try {
                                    def changedFiles = sh(
                                        script: """
                                            git diff --name-only origin/\${CHANGE_TARGET}...HEAD | \\
                                            grep -E '\\.(py|js|ts|jsx|tsx|tf|yml|yaml)\$' || true
                                        """,
                                        returnStdout: true
                                    ).trim()
                                    
                                    if (changedFiles) {
                                        scanTarget = changedFiles.split('\\n').join(' ')
                                        echo "Changed files: ${changedFiles}"
                                    } else {
                                        echo "No relevant files changed, skipping Semgrep scan"
                                        return
                                    }
                                } catch (Exception e) {
                                    echo "Failed to get changed files, falling back to full scan: ${e.getMessage()}"
                                    scanTarget = "."
                                }
                            }
                            
                            // Run Semgrep scan
                            sh """
                                semgrep --config .security-cache/semgrep-rules.yaml \\
                                        --sarif --output ${SECURITY_RESULTS}/semgrep-results.sarif \\
                                        --json --output ${SECURITY_RESULTS}/semgrep-results.json \\
                                        --verbose \\
                                        ${scanTarget}
                            """
                        }
                        
                        // Process and summarize results
                        script {
                            if (fileExists("${SECURITY_RESULTS}/semgrep-results.json")) {
                                def results = readJSON file: "${SECURITY_RESULTS}/semgrep-results.json"
                                def errors = results.results.findAll { it.extra.severity == 'ERROR' }.size()
                                def warnings = results.results.findAll { it.extra.severity == 'WARNING' }.size()
                                def info = results.results.findAll { it.extra.severity == 'INFO' }.size()
                                
                                echo "📊 Semgrep Results: ${errors} errors, ${warnings} warnings, ${info} info"
                                
                                // Store results for later stages
                                env.SEMGREP_ERRORS = errors.toString()
                                env.SEMGREP_WARNINGS = warnings.toString()
                                
                                // Create summary
                                writeFile file: "${REPORTS_DIR}/semgrep-summary.txt", text: """
Semgrep Security Analysis Results:
- Errors: ${errors}
- Warnings: ${warnings}
- Info: ${info}
- Total findings: ${errors + warnings + info}
"""
                                
                                // Fail build if critical errors found (configurable)
                                if (errors > 0) {
                                    echo "❌ Critical security violations found in Semgrep scan!"
                                    
                                    // Show error details
                                    results.results.findAll { it.extra.severity == 'ERROR' }.each { error ->
                                        echo "🔴 ${error.check_id}: ${error.extra.message} (${error.path}:${error.start.line})"
                                    }
                                    
                                    currentBuild.result = 'FAILURE'
                                    error("Critical security violations found!")
                                }
                            }
                        }
                    }
                }
                
                stage('Language-Specific Security') {
                    steps {
                        script {
                            def languages = env.LANGUAGES.split(',')
                            
                            languages.each { lang ->
                                echo "🔧 Running ${lang} specific security analysis..."
                                
                                switch(lang.trim()) {
                                    case 'python':
                                        sh """
                                            if find . -name "*.py" | head -1 | grep -q .; then
                                                echo "🐍 Running Python security tools..."
                                                
                                                # Bandit security analysis
                                                bandit -r . -f json -o ${SECURITY_RESULTS}/bandit-results.json || true
                                                
                                                # Safety dependency check
                                                pip freeze > ${SECURITY_RESULTS}/requirements-current.txt
                                                safety check --json --output ${SECURITY_RESULTS}/safety-results.json || true
                                                
                                                echo "Python security analysis completed"
                                            else
                                                echo "No Python files found, skipping Python analysis"
                                            fi
                                        """
                                        break
                                        
                                    case 'javascript':
                                        sh """
                                            if find . -name "*.js" -o -name "*.ts" -o -name "*.jsx" -o -name "*.tsx" | head -1 | grep -q .; then
                                                echo "📦 Running JavaScript security tools..."
                                                
                                                # ESLint with security rules
                                                if [[ -f .security-cache/javascript-config.json ]]; then
                                                    cp .security-cache/javascript-config.json .eslintrc.json
                                                fi
                                                
                                                npx eslint . --ext .js,.ts,.jsx,.tsx \\
                                                        --format json \\
                                                        --output-file ${SECURITY_RESULTS}/eslint-results.json || true
                                                
                                                # NPM audit (if package.json exists)
                                                if [[ -f package.json ]]; then
                                                    npm audit --audit-level moderate --json > ${SECURITY_RESULTS}/npm-audit-results.json || true
                                                fi
                                                
                                                echo "JavaScript security analysis completed"
                                            else
                                                echo "No JavaScript files found, skipping JavaScript analysis"
                                            fi
                                        """
                                        break
                                        
                                    case 'terraform':
                                        sh """
                                            if find . -name "*.tf" | head -1 | grep -q .; then
                                                echo "🏗️ Running Terraform security tools..."
                                                
                                                # Install TFLint if not available
                                                if ! command -v tflint &> /dev/null; then
                                                    curl -s https://raw.githubusercontent.com/terraform-linters/tflint/master/install_linux.sh | bash
                                                fi
                                                
                                                # TFLint analysis
                                                tflint --init || true
                                                tflint --format json > ${SECURITY_RESULTS}/tflint-results.json || true
                                                
                                                # Terraform validate (if possible)
                                                if command -v terraform &> /dev/null; then
                                                    terraform init -backend=false || true
                                                    terraform validate -json > ${SECURITY_RESULTS}/terraform-validate-results.json || true
                                                fi
                                                
                                                echo "Terraform security analysis completed"
                                            else
                                                echo "No Terraform files found, skipping Terraform analysis"
                                            fi
                                        """
                                        break
                                        
                                    default:
                                        echo "⚠️  Language '${lang}' not yet supported in this template"
                                }
                            }
                        }
                    }
                }
                
                stage('Enterprise Validation') {
                    when {
                        expression { env.API_AVAILABLE == 'true' }
                    }
                    steps {
                        echo "🏢 Running enterprise security validation..."
                        
                        sh """
                            export SECURITY_RULES_API_URL='${SECURITY_RULES_API_URL}'
                            export SECURITY_RULES_API_KEY='${SECURITY_RULES_API_KEY}'
                            
                            python .security-cache/security_rules_client.py \\
                                   --action validate-repository > ${SECURITY_RESULTS}/enterprise-validation.log 2>&1 || true
                        """
                    }
                }
            }
        }
        
        stage('📊 Results Analysis & Reporting') {
            steps {
                echo "📊 Analyzing security scan results..."
                
                script {
                    // Collect all results
                    def allResults = [:]
                    
                    // Process Semgrep results
                    if (fileExists("${SECURITY_RESULTS}/semgrep-results.json")) {
                        def semgrepResults = readJSON file: "${SECURITY_RESULTS}/semgrep-results.json"
                        allResults.semgrep = [
                            errors: semgrepResults.results.findAll { it.extra.severity == 'ERROR' }.size(),
                            warnings: semgrepResults.results.findAll { it.extra.severity == 'WARNING' }.size(),
                            info: semgrepResults.results.findAll { it.extra.severity == 'INFO' }.size()
                        ]
                    }
                    
                    // Process language-specific results
                    ['bandit-results.json', 'eslint-results.json', 'tflint-results.json'].each { resultFile ->
                        if (fileExists("${SECURITY_RESULTS}/${resultFile}")) {
                            echo "Found ${resultFile}"
                            // Process specific result formats as needed
                        }
                    }
                    
                    // Generate comprehensive report
                    def reportContent = """
# 🔒 Enterprise Security Scan Report

**Repository**: ${env.JOB_NAME}
**Branch**: ${env.BRANCH_NAME}
**Build**: ${env.BUILD_NUMBER}
**Scan Date**: ${new Date().format('yyyy-MM-dd HH:mm:ss')}

## 📊 Results Summary

### Semgrep Analysis
- 🔴 Errors: ${allResults.semgrep?.errors ?: 'N/A'}
- 🟡 Warnings: ${allResults.semgrep?.warnings ?: 'N/A'}
- ℹ️ Info: ${allResults.semgrep?.info ?: 'N/A'}

### Language-Specific Analysis
- Python (Bandit): ${fileExists("${SECURITY_RESULTS}/bandit-results.json") ? 'Completed ✅' : 'Skipped ⏭️'}
- JavaScript (ESLint): ${fileExists("${SECURITY_RESULTS}/eslint-results.json") ? 'Completed ✅' : 'Skipped ⏭️'}
- Terraform (TFLint): ${fileExists("${SECURITY_RESULTS}/tflint-results.json") ? 'Completed ✅' : 'Skipped ⏭️'}

### Enterprise Validation
- Status: ${fileExists("${SECURITY_RESULTS}/enterprise-validation.log") ? 'Completed ✅' : 'Skipped ⏭️'}

## 🎯 Recommendations

${allResults.semgrep?.errors > 0 ? '⚠️ **Critical**: Fix all ERROR level security violations before deployment' : '✅ No critical security violations found'}

${allResults.semgrep?.warnings > 0 ? '💡 **Advisory**: Review and address WARNING level findings when possible' : ''}

---
*Generated by Enterprise Security Pipeline v1.0*
"""
                    
                    writeFile file: "${REPORTS_DIR}/security-report.md", text: reportContent
                    
                    // Set build status based on results  
                    if (allResults.semgrep?.errors > 0) {
                        currentBuild.result = 'FAILURE'
                        echo "❌ Build failed due to security violations"
                    } else if (allResults.semgrep?.warnings > 0) {
                        currentBuild.result = 'UNSTABLE'
                        echo "⚠️ Build unstable due to security warnings"
                    } else {
                        echo "✅ Security scan passed successfully"
                    }
                }
            }
        }
    }
    
    // Post-build actions
    post {
        always {
            // Archive security results
            archiveArtifacts artifacts: "${SECURITY_RESULTS}/**/*", allowEmptyArchive: true
            archiveArtifacts artifacts: "${REPORTS_DIR}/**/*", allowEmptyArchive: true
            
            // Publish security reports (if plugins available)
            script {
                // Publish SARIF results to Jenkins Security Warnings plugin (if available)
                try {
                    if (fileExists("${SECURITY_RESULTS}/semgrep-results.sarif")) {
                        publishWarnings([
                            enabledForFailure: true,
                            tools: [sarif(pattern: "${SECURITY_RESULTS}/semgrep-results.sarif")]
                        ])
                    }
                } catch (Exception e) {
                    echo "Security Warnings plugin not available: ${e.getMessage()}"
                }
            }
        }
        
        success {
            echo "✅ Security pipeline completed successfully!"
            
            // Send success notification (configure as needed)
            script {
                if (env.SLACK_WEBHOOK) {
                    slackSend(
                        channel: '#security',
                        color: 'good',
                        message: "✅ Security scan passed for ${env.JOB_NAME} #${env.BUILD_NUMBER}"
                    )
                }
            }
        }
        
        failure {
            echo "❌ Security pipeline failed!"
            
            // Send failure notification
            script {
                if (env.SLACK_WEBHOOK) {
                    slackSend(
                        channel: '#security',
                        color: 'danger',
                        message: "❌ Security scan failed for ${env.JOB_NAME} #${env.BUILD_NUMBER} - ${env.BUILD_URL}"
                    )
                }
            }
        }
        
        unstable {
            echo "⚠️ Security pipeline completed with warnings"
            
            script {
                if (env.SLACK_WEBHOOK) {
                    slackSend(
                        channel: '#security',
                        color: 'warning',
                        message: "⚠️ Security scan completed with warnings for ${env.JOB_NAME} #${env.BUILD_NUMBER}"
                    )
                }
            }
        }
        
        cleanup {
            // Cleanup temporary files
            sh """
                rm -rf .security-cache/
                rm -rf ${SECURITY_RESULTS}/
            """
        }
    }
}