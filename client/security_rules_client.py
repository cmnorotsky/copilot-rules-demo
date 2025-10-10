#!/usr/bin/env python3
"""
Client library for consuming Enterprise Security Rules from other repositories.
This script can be used by other applications to integrate with the security rules API.
"""

import requests
import json
import yaml
import os
import sys
from typing import Dict, List, Optional, Union
from pathlib import Path

class SecurityRulesClient:
    """Client for interacting with the Enterprise Security Rules API."""
    
    def __init__(self, api_url: str = None, api_key: str = None):
        """
        Initialize the Security Rules Client.
        
        Args:
            api_url: Base URL of the security rules API
            api_key: Optional API key for authentication
        """
        self.api_url = api_url or os.environ.get('SECURITY_RULES_API_URL', 'http://localhost:5000')
        self.api_key = api_key or os.environ.get('SECURITY_RULES_API_KEY')
        self.session = requests.Session()
        
        if self.api_key:
            self.session.headers.update({'Authorization': f'Bearer {self.api_key}'})
    
    def get_copilot_instructions(self, language: Optional[str] = None) -> Dict:
        """Fetch Copilot instructions from the security rules API."""
        params = {'language': language} if language else {}
        response = self.session.get(f'{self.api_url}/api/v1/copilot/instructions', params=params)
        response.raise_for_status()
        return response.json()['data']
    
    def get_semgrep_rules(self, language: Optional[str] = None, format_type: str = 'json') -> Union[Dict, str]:
        """Fetch Semgrep rules from the security rules API."""
        params = {'format': format_type}
        if language:
            params['language'] = language
        
        response = self.session.get(f'{self.api_url}/api/v1/semgrep/rules', params=params)
        response.raise_for_status()
        
        if format_type == 'yaml':
            return response.text
        return response.json()['data']
    
    def get_linting_config(self, language: str) -> Dict:
        """Fetch linting configuration for a specific language."""
        response = self.session.get(f'{self.api_url}/api/v1/linting/config/{language}')
        response.raise_for_status()
        return response.json()['data']
    
    def validate_code(self, code: str, language: str, filename: str = 'unknown') -> Dict:
        """Validate code against security rules."""
        payload = {
            'code': code,
            'language': language,
            'filename': filename
        }
        response = self.session.post(f'{self.api_url}/api/v1/validate', json=payload)
        response.raise_for_status()
        return response.json()['data']
    
    def setup_pre_commit_hook(self, target_dir: str = '.'):
        """Setup pre-commit hooks with enterprise security rules."""
        pre_commit_config = {
            'repos': [
                {
                    'repo': 'https://github.com/pre-commit/pre-commit-hooks',
                    'rev': 'v4.5.0',
                    'hooks': [
                        {'id': 'trailing-whitespace'},
                        {'id': 'end-of-file-fixer'},
                        {'id': 'check-yaml'},
                        {'id': 'check-json'}
                    ]
                },
                {
                    'repo': 'local',
                    'hooks': [
                        {
                            'id': 'enterprise-security-scan',
                            'name': 'Enterprise Security Rules Validation',
                            'entry': f'python -c \"import sys; sys.path.append(\\"{os.path.dirname(__file__)}/client\\"); from security_rules_client import SecurityRulesClient; client = SecurityRulesClient(); sys.exit(0 if client.validate_files_in_commit() else 1)\"',
                            'language': 'system',
                            'pass_filenames': True
                        }
                    ]
                }
            ]
        }
        
        config_path = Path(target_dir) / '.pre-commit-config.yaml'
        with open(config_path, 'w') as f:
            yaml.dump(pre_commit_config, f, default_flow_style=False)
        
        print(f"Pre-commit configuration written to {config_path}")
    
    def setup_github_workflow(self, target_dir: str = '.'):
        """Setup GitHub Actions workflow with enterprise security rules."""
        workflow_content = f'''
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
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.9'
      
      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          pip install requests pyyaml
      
      - name: Download Security Rules Client
        run: |
          curl -o security_rules_client.py https://raw.githubusercontent.com/cmnorotsky/copilot-rules-demo/main/client/security_rules_client.py
      
      - name: Run Security Validation
        env:
          SECURITY_RULES_API_URL: ${{{{ secrets.SECURITY_RULES_API_URL }}}}
          SECURITY_RULES_API_KEY: ${{{{ secrets.SECURITY_RULES_API_KEY }}}}
        run: |
          python security_rules_client.py --action validate-repository
      
      - name: Fetch Semgrep Rules
        env:
          SECURITY_RULES_API_URL: ${{{{ secrets.SECURITY_RULES_API_URL }}}}
        run: |
          curl -H "Accept: text/yaml" \\
               "$SECURITY_RULES_API_URL/api/v1/semgrep/rules?format=yaml" \\
               -o semgrep-rules.yaml
      
      - name: Run Semgrep
        uses: returntocorp/semgrep-action@v1
        with:
          config: semgrep-rules.yaml
          generateSarif: "1"
      
      - name: Upload SARIF file
        uses: github/codeql-action/upload-sarif@v2
        with:
          sarif_file: semgrep.sarif
        if: always()
'''
        
        workflow_dir = Path(target_dir) / '.github' / 'workflows'
        workflow_dir.mkdir(parents=True, exist_ok=True)
        workflow_path = workflow_dir / 'enterprise-security.yml'
        
        with open(workflow_path, 'w') as f:
            f.write(workflow_content)
        
        print(f"GitHub Actions workflow written to {workflow_path}")
    
    def validate_files_in_commit(self) -> bool:
        """Validate files in the current commit against security rules."""
        import subprocess
        
        # Get list of staged files
        result = subprocess.run(['git', 'diff', '--cached', '--name-only'], 
                              capture_output=True, text=True)
        
        if result.returncode != 0:
            print(\"Error getting staged files\")
            return False
        
        staged_files = result.stdout.strip().split('\\n') if result.stdout.strip() else []
        
        all_passed = True
        for file_path in staged_files:
            if self._should_validate_file(file_path):
                if not self._validate_file(file_path):
                    all_passed = False
        
        return all_passed
    
    def _should_validate_file(self, file_path: str) -> bool:
        \"\"\"Check if a file should be validated based on its extension.\"\"\"
        extensions = {'.py', '.js', '.ts', '.tf', '.java', '.go', '.cs', '.rb', '.php'}
        return Path(file_path).suffix in extensions
    
    def _validate_file(self, file_path: str) -> bool:
        \"\"\"Validate a single file against security rules.\"\"\"
        try:
            # Determine language from file extension
            extension_to_language = {
                '.py': 'python',
                '.js': 'javascript',
                '.ts': 'typescript',
                '.tf': 'terraform',
                '.java': 'java',
                '.go': 'go',
                '.cs': 'csharp',
                '.rb': 'ruby',
                '.php': 'php'
            }
            
            file_ext = Path(file_path).suffix
            language = extension_to_language.get(file_ext)
            
            if not language:
                return True  # Skip validation for unknown file types
            
            with open(file_path, 'r', encoding='utf-8') as f:
                code = f.read()
            
            validation_result = self.validate_code(code, language, file_path)
            
            if not validation_result['passed']:
                print(f\"\\n❌ Security violations found in {file_path}:\")
                for violation in validation_result['violations']:
                    print(f\"  - {violation['message']}\")
                return False
            else:
                print(f\"✅ {file_path} passed security validation\")
                return True
                
        except Exception as e:
            print(f\"Error validating {file_path}: {e}\")
            return False
    
    def export_rules_to_file(self, output_path: str, format_type: str = 'yaml', language: Optional[str] = None):
        \"\"\"Export rules to a local file for offline use.\"\"\"
        rules = self.get_semgrep_rules(language, format_type)
        
        with open(output_path, 'w') as f:
            if format_type == 'yaml':
                f.write(rules)
            else:
                json.dump(rules, f, indent=2)
        
        print(f\"Rules exported to {output_path}\")


# CLI interface
if __name__ == \"__main__\":
    import argparse
    
    parser = argparse.ArgumentParser(description='Enterprise Security Rules Client')
    parser.add_argument('--api-url', help='Security Rules API URL')
    parser.add_argument('--api-key', help='API key for authentication')
    parser.add_argument('--action', choices=['setup-pre-commit', 'setup-github-workflow', 
                                            'validate-repository', 'export-rules', 'validate-file'],
                       required=True, help='Action to perform')
    parser.add_argument('--language', help='Programming language filter')
    parser.add_argument('--file-path', help='Path to file for validation')
    parser.add_argument('--output-path', help='Output path for exported rules')
    parser.add_argument('--format', default='yaml', choices=['yaml', 'json'], help='Export format')
    
    args = parser.parse_args()
    
    client = SecurityRulesClient(args.api_url, args.api_key)
    
    try:
        if args.action == 'setup-pre-commit':
            client.setup_pre_commit_hook()
            
        elif args.action == 'setup-github-workflow':
            client.setup_github_workflow()
            
        elif args.action == 'validate-repository':
            success = client.validate_files_in_commit()
            sys.exit(0 if success else 1)
            
        elif args.action == 'validate-file':
            if not args.file_path:
                print(\"--file-path is required for validate-file action\")
                sys.exit(1)
            success = client._validate_file(args.file_path)
            sys.exit(0 if success else 1)
            
        elif args.action == 'export-rules':
            if not args.output_path:
                print(\"--output-path is required for export-rules action\")
                sys.exit(1)
            client.export_rules_to_file(args.output_path, args.format, args.language)
            
    except Exception as e:
        print(f\"Error: {e}\")
        sys.exit(1)