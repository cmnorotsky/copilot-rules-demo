# Copilot Instructions
When generating code, follow these rules:
- Do not use hard-coded credentials.
- Always use parameterized queries, never string concatenation for SQL.
- Use environment variables for secrets, not inline values.
- For Python, use `logging` instead of `print()`.
- For Terraform, enforce tags on all resources.
