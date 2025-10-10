# Enterprise Copilot Security Instructions

When generating code, always follow these enterprise security guidelines:

## 🔒 General Security Rules
- **Never hard-code credentials** - Use environment variables or secure configuration management
- **Always validate input** - Sanitize and validate all user inputs before processing
- **Use secure defaults** - Choose the most secure option when multiple alternatives exist
- **Follow least privilege principle** - Grant minimal necessary permissions
- **Implement proper error handling** - Don't expose sensitive information in error messages

## 🐍 Python Security Guidelines
- Use `logging` module instead of `print()` statements for production code
- Always use parameterized queries, never string concatenation for SQL
- Use `secrets` module for cryptographically secure random numbers, not `random`
- Implement proper input validation with libraries like `marshmallow` or `pydantic`
- Use `subprocess` with `shell=False` and validate all inputs
- Avoid `eval()`, `exec()`, and `compile()` with user-controlled input
- Use context managers for file operations and database connections
- Implement proper exception handling without revealing system internals
- Use `cryptography` library for encryption, avoid deprecated functions like MD5/SHA1
- Pin dependency versions in requirements.txt and regularly audit for vulnerabilities

## 🌐 JavaScript/TypeScript Security Guidelines
- Use `textContent` instead of `innerHTML` when displaying user data
- Implement Content Security Policy (CSP) headers
- Avoid `eval()`, `Function()`, or dynamic code execution
- Use proper CORS configuration (avoid wildcard `*` in production)
- Implement CSRF protection for state-changing operations
- Validate all API inputs server-side regardless of client-side validation
- Use secure HTTP headers (HSTS, X-Frame-Options, etc.)
- Implement proper authentication and session management
- Use HTTPS for all data transmission
- Sanitize data before inserting into DOM

## 🏗️ Terraform Security Guidelines
- Enforce tags on all resources for proper governance and cost tracking
- Never allow public access to S3 buckets unless explicitly required
- Restrict SSH (port 22) and RDP (port 3389) access from 0.0.0.0/0
- Enable encryption at rest and in transit for all data stores
- Use specific AMI IDs instead of latest for reproducibility
- Implement proper IAM roles with minimal necessary permissions
- Enable VPC Flow Logs for network monitoring
- Use AWS Config rules for compliance monitoring
- Implement backup and disaster recovery strategies
- Review and limit security group rules regularly

## ☁️ Cloud Security Guidelines
- Use managed identity/service accounts instead of access keys when possible
- Enable multi-factor authentication for all admin accounts
- Implement network segmentation and private subnets
- Use infrastructure as code for consistency and auditability
- Enable logging and monitoring for all services
- Implement proper secret rotation policies
- Use cloud-native security services (AWS GuardDuty, Azure Security Center)
- Regular security assessments and penetration testing

## 📊 Database Security Guidelines
- Always use parameterized queries or prepared statements
- Implement database connection pooling securely
- Use database-level permissions appropriately
- Encrypt sensitive data at rest using strong encryption
- Implement database audit logging
- Use read replicas for reporting to reduce load on primary database
- Regular backup testing and disaster recovery procedures
- Implement proper data retention and purging policies

## 🔐 API Security Guidelines
- Implement proper authentication (OAuth 2.0, JWT with secure practices)
- Use HTTPS for all API communications
- Implement rate limiting and throttling
- Validate all inputs and sanitize outputs
- Use proper HTTP status codes and error messages
- Implement API versioning strategy
- Use correlation IDs for request tracing
- Implement proper CORS policies
- Document security requirements in API specifications

## 🚀 DevOps Security Guidelines
- Implement security scanning in CI/CD pipelines
- Use signed container images and scan for vulnerabilities
- Implement proper secrets management (Azure Key Vault, AWS Secrets Manager)
- Use infrastructure as code with security scanning
- Implement proper access controls for deployment pipelines
- Regular security updates and patch management
- Implement proper logging and monitoring
- Use immutable infrastructure patterns

## 📝 Code Quality Guidelines
- Write unit tests for all security-critical functions
- Implement proper code review processes
- Use static analysis tools (Semgrep, SonarQube, etc.)
- Document security assumptions and requirements
- Follow secure coding standards for the specific language
- Implement proper dependency management and vulnerability scanning
- Use secure development lifecycle (SDL) practices

## 🚨 Incident Response Guidelines
- Implement proper logging for security events
- Use structured logging with correlation IDs
- Implement alerting for security-relevant events
- Document incident response procedures
- Regular security drills and tabletop exercises
- Implement proper forensic capabilities
- Have communication plans for security incidents

## 💡 Examples of Secure Code Patterns

### Python: Secure Database Query
```python
# ✅ Good - Parameterized query
def get_user_by_email(email: str):
    cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
    return cursor.fetchone()

# ❌ Bad - SQL injection risk
def get_user_by_email_bad(email: str):
    cursor.execute(f"SELECT * FROM users WHERE email = '{email}'")
```

### JavaScript: XSS Prevention
```javascript
// ✅ Good - Safe text content
function displayMessage(message) {
    const element = document.createElement('p');
    element.textContent = message;  // Automatically escaped
    return element;
}

// ❌ Bad - XSS vulnerability
function displayMessageBad(message) {
    return `<p>${message}</p>`;  // Not escaped
}
```

### Terraform: Secure S3 Bucket
```hcl
# ✅ Good - Secure S3 configuration
resource "aws_s3_bucket" "secure_bucket" {
  bucket = "my-secure-bucket"
  
  tags = {
    Environment = var.environment
    Project     = var.project_name
    Owner       = var.owner
  }
}

resource "aws_s3_bucket_public_access_block" "secure_bucket_pab" {
  bucket = aws_s3_bucket.secure_bucket.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}
```

## 🔍 When to Escalate
Always escalate to the security team when:
- Implementing authentication or authorization systems
- Handling payment or financial data
- Processing personally identifiable information (PII)
- Integrating with external APIs that handle sensitive data
- Implementing cryptographic functions
- Unsure about security implications of a design decision

Remember: **Security is everyone's responsibility!** When in doubt, choose the more secure option and consult with the security team.
