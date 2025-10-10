# Python Secure Coding Guidelines

## Authentication & Authorization
- Use environment variables for sensitive data (API keys, passwords, tokens)
- Never hard-code credentials in source code
- Implement proper session management with secure session tokens
- Use OAuth 2.0 or similar standards for authentication
- Implement proper role-based access control (RBAC)

## Input Validation & Sanitization
- Apply input validation with proper sanitization for all user inputs
- Use parameterized queries to prevent SQL injection
- Validate file uploads and restrict file types
- Implement proper input length limits
- Use whitelist validation instead of blacklist when possible

## Cryptography & Secrets
- Use `secrets` module for cryptographically secure random numbers
- Use `cryptography` library for encryption operations
- Never use deprecated cryptographic functions (MD5, SHA1 for security)
- Implement proper key management practices
- Use TLS 1.2+ for all network communications

## Error Handling & Logging
- Use `logging` module instead of `print()` statements
- Never log sensitive information (passwords, tokens, PII)
- Implement proper error handling without revealing system internals
- Use structured logging with appropriate log levels
- Implement log rotation and secure log storage

## Dependencies & Imports
- Pin dependency versions in requirements.txt
- Regularly audit dependencies for known vulnerabilities
- Use virtual environments for isolation
- Avoid importing from user-controllable paths
- Use `importlib` safely when dynamic imports are necessary

## File Operations & System Calls
- Validate file paths to prevent directory traversal attacks
- Use absolute paths instead of relative paths when possible
- Implement proper file permission checks
- Avoid using `eval()`, `exec()`, or `compile()` with user input
- Use `subprocess` module safely with proper input validation
- Use context managers for file and DB operations

## Web Application Security (Django/Flask)
- Enable CSRF protection for all forms
- Use secure session configuration
- Implement proper CORS policies
- Set security headers (HSTS, CSP, X-Frame-Options)
- Validate and sanitize template variables to prevent XSS

## Database Security
- Use ORM query methods instead of raw SQL when possible
- Implement database connection pooling securely
- Use database-level permissions appropriately
- Encrypt sensitive data at rest
- Implement database audit logging

## Code Quality & Security Practices
- Use type hints for better code clarity and IDE support
- Implement proper exception handling
- Follow the principle of least privilege
- Use context managers for resource management
- Implement proper data validation with schemas (e.g., marshmallow, pydantic)

## Example Secure Code Patterns

### Secure Configuration Management
```python
import os
from cryptography.fernet import Fernet

# ✅ Good: Use environment variables
API_KEY = os.environ.get('API_KEY')
if not API_KEY:
    raise ValueError("API_KEY environment variable is required")

# ✅ Good: Proper encryption
def encrypt_sensitive_data(data: str, key: bytes) -> bytes:
    fernet = Fernet(key)
    return fernet.encrypt(data.encode())
```

### Secure Database Operations
```python
# ✅ Good: Parameterized queries
def get_user_by_id(user_id: int):
    cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
    return cursor.fetchone()

# ❌ Bad: String concatenation (SQL injection risk)
def get_user_by_id_bad(user_id: int):
    cursor.execute(f"SELECT * FROM users WHERE id = {user_id}")
```

### Secure Input Validation
```python
from marshmallow import Schema, fields, ValidationError

class UserSchema(Schema):
    email = fields.Email(required=True)
    age = fields.Integer(validate=lambda x: 0 <= x <= 150)
    
def validate_user_input(data: dict) -> dict:
    schema = UserSchema()
    try:
        return schema.load(data)
    except ValidationError as err:
        raise ValueError(f"Invalid input: {err.messages}")
```
