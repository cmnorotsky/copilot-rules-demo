# 🎯 Best Practices & Templates

This directory contains production-ready templates and best practices for integrating enterprise security rules into your development workflows.

## 📁 Directory Structure

```
templates/
├── github-actions/           # GitHub Actions workflow templates
├── jenkins/                  # Jenkins pipeline templates  
├── azure-devops/            # Azure Pipelines templates
├── gitlab-ci/               # GitLab CI/CD templates
├── docker/                  # Docker integration templates
├── pre-commit/              # Pre-commit hook configurations
├── vscode/                  # VS Code integration settings
└── makefile/                # Makefile integration examples
```

## 🚀 Quick Template Usage

### GitHub Actions Template
```bash
# Copy the security scanning workflow
cp templates/github-actions/security-scan.yml .github/workflows/

# Customize for your repository
sed -i 's/YOUR_API_URL/https://security-api.company.com/' .github/workflows/security-scan.yml
```

### Jenkins Pipeline Template  
```bash
# Copy the Jenkinsfile template
cp templates/jenkins/security-pipeline.groovy Jenkinsfile

# Update with your API endpoint
vim Jenkinsfile  # Edit SECURITY_API_URL
```

### Pre-commit Integration
```bash
# Use the comprehensive pre-commit template
cp templates/pre-commit/enterprise-config.yaml .pre-commit-config.yaml
pre-commit install
```

## 📋 Best Practice Guidelines

### 1. **Security Scanning Strategy**

#### ✅ Recommended Approach
- **Pre-commit hooks**: Catch issues before they enter the repository
- **PR validation**: Automated scanning on pull requests  
- **Main branch protection**: Block merges with security violations
- **Scheduled scans**: Daily/weekly full repository analysis
- **Dependency scanning**: Regular vulnerability assessment

#### 🔄 Security Scan Frequency
| Stage | Frequency | Tool | Purpose |
|-------|-----------|------|---------|
| **Pre-commit** | Every commit | Client library | Fast feedback |
| **PR Validation** | Every PR | Semgrep + Custom | Block violations |
| **Main Branch** | Every merge | Full suite | Comprehensive check |
| **Scheduled** | Daily | All tools | Drift detection |
| **Release** | Every release | Security audit | Compliance verification |

### 2. **Integration Patterns**

#### Pattern A: API-First Integration (Recommended for Microservices)
```yaml
# .github/workflows/security.yml
steps:
  - name: Fetch Security Rules
    run: |
      curl -H "Authorization: Bearer ${{ secrets.SECURITY_API_KEY }}" \
           "${{ vars.SECURITY_API_URL }}/api/v1/semgrep/rules?format=yaml" \
           -o security-rules.yaml
  
  - name: Run Security Scan
    run: semgrep --config security-rules.yaml --sarif --output results.sarif .
```

#### Pattern B: Submodule Integration (Recommended for Monorepos)
```yaml
# .github/workflows/security.yml  
steps:
  - name: Checkout with Security Rules
    uses: actions/checkout@v4
    with:
      submodules: recursive
  
  - name: Run Security Scan
    run: |
      python security-rules/api/security_rules_api.py --action validate-repository
```

#### Pattern C: Package Integration (Future)
```yaml
# When available as npm/pip package
steps:
  - name: Install Security Rules
    run: |
      npm install @company/security-rules  # or pip install company-security-rules
  
  - name: Run Security Validation
    run: security-rules validate .
```

### 3. **Configuration Management**

#### Environment Variables (Recommended)
```bash
# Required
SECURITY_RULES_API_URL=https://security-api.company.com
SECURITY_RULES_API_KEY=your-api-key-here

# Optional
SECURITY_RULES_LANGUAGE=python,javascript,terraform
SECURITY_RULES_SEVERITY=ERROR,WARNING
SECURITY_RULES_EXCLUDE_PATHS=tests/,docs/
```

#### Configuration File (`.security-rules.yml`)
```yaml
# Enterprise security rules configuration
api:
  url: https://security-api.company.com
  key: ${SECURITY_RULES_API_KEY}
  timeout: 30

scanning:
  languages:
    - python
    - javascript  
    - terraform
  severity_levels:
    - ERROR
    - WARNING
  exclude_paths:
    - tests/
    - docs/
    - node_modules/
    - .git/

notifications:
  slack_webhook: ${SLACK_SECURITY_WEBHOOK}
  email: security-team@company.com
  
compliance:
  required_coverage: 90
  max_violations: 0
  track_metrics: true
```

### 4. **Error Handling & Resilience**

#### Graceful Degradation Pattern
```bash
#!/bin/bash
# Fetch rules with fallback
if ! curl -f "$SECURITY_API_URL/api/v1/semgrep/rules?format=yaml" -o rules.yaml; then
    echo "⚠️  API unavailable, using cached rules"
    cp .cache/security-rules.yaml rules.yaml || {
        echo "❌ No cached rules available, using minimal defaults"
        echo "rules: []" > rules.yaml
    }
fi

# Run scan with timeout
timeout 300 semgrep --config rules.yaml . || {
    echo "⚠️  Security scan timed out, manual review required"
    exit 1
}
```

#### Retry Logic Pattern
```python
import requests
import time
from functools import wraps

def retry_api_call(max_retries=3, delay=1):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except requests.RequestException as e:
                    if attempt == max_retries - 1:
                        raise
                    print(f"Attempt {attempt + 1} failed: {e}, retrying in {delay}s...")
                    time.sleep(delay)
                    delay *= 2  # Exponential backoff
            return wrapper
    return decorator

@retry_api_call(max_retries=3)
def fetch_security_rules():
    response = requests.get(f"{API_URL}/api/v1/semgrep/rules")
    response.raise_for_status()
    return response.text
```

### 5. **Performance Optimization**

#### Caching Strategy
```bash
# Cache rules locally with TTL
CACHE_FILE=".cache/security-rules.yaml"
CACHE_TTL=3600  # 1 hour

if [[ ! -f "$CACHE_FILE" ]] || [[ $(($(date +%s) - $(stat -c %Y "$CACHE_FILE"))) -gt $CACHE_TTL ]]; then
    echo "🔄 Refreshing security rules cache..."
    mkdir -p .cache
    curl "$SECURITY_API_URL/api/v1/semgrep/rules?format=yaml" -o "$CACHE_FILE"
fi

semgrep --config "$CACHE_FILE" .
```

#### Incremental Scanning
```python
# Only scan changed files in CI
import subprocess
import sys

def get_changed_files():
    """Get list of files changed in this PR/commit."""
    if 'GITHUB_EVENT_NAME' in os.environ and os.environ['GITHUB_EVENT_NAME'] == 'pull_request':
        # PR context - scan only changed files
        result = subprocess.run(['git', 'diff', '--name-only', 'origin/main'], 
                              capture_output=True, text=True)
        return result.stdout.strip().split('\n')
    else:
        # Full scan for main branch
        return ['.']

changed_files = get_changed_files()
if changed_files and changed_files != ['']:
    # Run focused scan on changed files
    for file in changed_files:
        if file.endswith(('.py', '.js', '.ts', '.tf')):
            validate_file(file)
```

### 6. **Compliance & Reporting**

#### Compliance Dashboard Integration
```python
# Send metrics to compliance dashboard
def report_security_metrics(scan_results):
    metrics = {
        'timestamp': datetime.utcnow().isoformat(),
        'repository': os.environ.get('GITHUB_REPOSITORY'),
        'branch': os.environ.get('GITHUB_REF_NAME'),
        'total_files_scanned': scan_results.get('files_scanned', 0),
        'violations_found': len(scan_results.get('violations', [])),
        'violations_by_severity': {
            'ERROR': len([v for v in scan_results.get('violations', []) if v.get('severity') == 'ERROR']),
            'WARNING': len([v for v in scan_results.get('violations', []) if v.get('severity') == 'WARNING'])
        }
    }
    
    # Send to compliance API
    requests.post(
        f"{COMPLIANCE_API_URL}/security-metrics",
        json=metrics,
        headers={'Authorization': f'Bearer {COMPLIANCE_API_KEY}'}
    )
```

#### Audit Trail Pattern
```bash
# Log all security scans for audit purposes
LOG_FILE="/var/log/security-scans/$(date +%Y-%m-%d).log"
mkdir -p "$(dirname "$LOG_FILE")"

echo "$(date -Iseconds) - Starting security scan for $GITHUB_REPOSITORY ($GITHUB_SHA)" >> "$LOG_FILE"
semgrep --config rules.yaml --json . > scan-results.json
echo "$(date -Iseconds) - Security scan completed with $(jq '.results | length' scan-results.json) findings" >> "$LOG_FILE"
```

### 7. **Team Integration Best Practices**

#### Developer Onboarding Checklist
- [ ] Install pre-commit hooks: `python security_client.py --action setup-pre-commit`
- [ ] Configure IDE with security rules
- [ ] Complete security training materials
- [ ] Test security scan locally: `python security_client.py --action validate-repository`
- [ ] Review team-specific security guidelines
- [ ] Set up notification preferences

#### Security Champion Program
```yaml
# .github/CODEOWNERS - Require security review
# Security-sensitive files
/src/auth/ @security-champions
/src/crypto/ @security-champions  
*.tf @security-champions @infrastructure-team

# Security configuration files
/.security-rules.yml @security-team
/semgrep/ @security-team
/.pre-commit-config.yaml @security-team
```

### 8. **Troubleshooting Guide**

#### Common Issues & Solutions

**Issue**: API timeout or unavailable
```bash
# Solution: Use cached rules
if ! timeout 10 curl -f "$API_URL/health"; then
    echo "Using cached security rules due to API unavailability"
    cp .cache/backup-rules.yaml security-rules.yaml
fi
```

**Issue**: False positive security findings
```yaml
# Solution: Create suppression file
# .semgrep-ignore
# Suppress specific finding with justification
src/legacy/old_crypto.py:42 # Legacy code, remediation tracked in JIRA-123
```

**Issue**: Performance impact on large repositories
```bash
# Solution: Parallel scanning
find . -name "*.py" | xargs -n 10 -P 4 semgrep --config rules.yaml
```

## 📖 Template Usage Examples

### Example 1: New Python Project Setup
```bash
# 1. Clone your new project
git clone https://github.com/company/new-python-app.git
cd new-python-app

# 2. Add security rules integration
curl -o setup_security.py https://security-api.company.com/templates/python/setup_security.py
python setup_security.py

# 3. Verify integration
python -m pytest security_tests/
```

### Example 2: Existing React App Integration
```bash
# 1. Navigate to your React app
cd existing-react-app

# 2. Download and run JavaScript integration template
curl -o integrate_security.js https://security-api.company.com/templates/javascript/integrate_security.js
node integrate_security.js

# 3. Update package.json with security scripts
npm run security:scan
```

### Example 3: Terraform Infrastructure Security
```bash
# 1. In your Terraform directory
cd infrastructure/

# 2. Set up Terraform security scanning
curl -o setup_terraform_security.sh https://security-api.company.com/templates/terraform/setup_security.sh
chmod +x setup_terraform_security.sh && ./setup_terraform_security.sh

# 3. Run infrastructure security scan
terraform init
terraform plan
make security-scan
```

## 🏆 Success Metrics

Track these metrics to measure the success of your security integration:

### Technical Metrics
- **Security rule coverage**: % of repositories with security scanning enabled
- **Violation detection rate**: Number of security issues caught before production
- **Time to remediation**: Average time from detection to fix
- **False positive rate**: % of flagged issues that are not actual vulnerabilities

### Process Metrics  
- **Developer adoption rate**: % of developers actively using security tools
- **Pre-commit hook usage**: % of commits going through security validation
- **Training completion**: % of team members completing security training
- **Security champion engagement**: Active participation in security reviews

### Business Metrics
- **Security incident reduction**: Decrease in production security incidents
- **Compliance score improvement**: Better audit results and compliance ratings
- **Cost avoidance**: Estimated cost of prevented security incidents
- **Time savings**: Reduced manual security review time

Remember: **Security is a journey, not a destination**. These templates and practices should be continuously improved based on your organization's evolving needs and threat landscape.