#!/usr/bin/env python3
"""
Enterprise Security Rules API
This module provides programmatic access to enterprise security rules and standards.
"""

import json
import yaml
import os
from typing import Dict, List, Optional, Union
from pathlib import Path

class SecurityRulesAPI:
    """
    API for accessing enterprise security rules and standards.
    Other applications can use this to fetch and validate against security rules.
    """
    
    def __init__(self, rules_repo_path: str = None):
        """Initialize the Security Rules API."""
        self.repo_path = Path(rules_repo_path) if rules_repo_path else Path(__file__).parent.parent
        self.rules_cache = {}
    
    def get_copilot_instructions(self, language: Optional[str] = None) -> Dict:
        """
        Get Copilot instructions for secure coding.
        
        Args:
            language: Optional language filter (python, javascript, terraform, etc.)
            
        Returns:
            Dict containing copilot instructions
        """
        instructions = {
            'general': self._load_copilot_general_instructions(),
            'languages': {}
        }
        
        if language:
            instructions['languages'][language] = self._load_language_specific_instructions(language)
        else:
            # Load all language-specific instructions
            secure_coding_dir = self.repo_path / 'secure_coding'
            for file_path in secure_coding_dir.glob('*.md'):
                if file_path.name != 'general.md':
                    lang = file_path.stem
                    instructions['languages'][lang] = self._load_language_specific_instructions(lang)
        
        return instructions
    
    def get_semgrep_rules(self, language: Optional[str] = None) -> Dict:
        """
        Get Semgrep rules for static analysis.
        
        Args:
            language: Optional language filter
            
        Returns:
            Dict containing semgrep rules
        """
        rules_file = self.repo_path / 'semgrep' / 'rules.yaml'
        if not rules_file.exists():
            return {'rules': []}
        
        with open(rules_file, 'r') as f:
            rules = yaml.safe_load(f)
        
        if language:
            # Filter rules by language
            filtered_rules = []
            for rule in rules.get('rules', []):
                if self._rule_applies_to_language(rule, language):
                    filtered_rules.append(rule)
            rules['rules'] = filtered_rules
        
        return rules
    
    def get_linting_config(self, language: str) -> Dict:
        """
        Get linting configuration for a specific language.
        
        Args:
            language: Programming language
            
        Returns:
            Dict containing linting configuration
        """
        linters_dir = self.repo_path / 'linters'
        config_file = linters_dir / f'{language}.json'
        
        if config_file.exists():
            with open(config_file, 'r') as f:
                return json.load(f)
        
        # Return default configuration if specific config doesn't exist
        return self._get_default_linting_config(language)
    
    def validate_code_against_rules(self, code: str, language: str) -> Dict:
        """
        Validate code against enterprise security rules.
        
        Args:
            code: Code to validate
            language: Programming language of the code
            
        Returns:
            Dict containing validation results
        """
        results = {
            'passed': True,
            'violations': [],
            'warnings': [],
            'language': language
        }
        
        # Get rules for the language
        semgrep_rules = self.get_semgrep_rules(language)
        
        # Here you would integrate with actual static analysis tools
        # For now, we'll do basic pattern matching
        violations = self._basic_pattern_validation(code, language)
        
        if violations:
            results['passed'] = False
            results['violations'] = violations
        
        return results
    
    def export_rules_for_ci_cd(self, format: str = 'yaml') -> str:
        """
        Export rules in a format suitable for CI/CD integration.
        
        Args:
            format: Export format (yaml, json, sarif)
            
        Returns:
            String representation of rules in specified format
        """
        all_rules = {
            'copilot_instructions': self.get_copilot_instructions(),
            'semgrep_rules': self.get_semgrep_rules(),
            'pre_commit_config': self._load_pre_commit_config()
        }
        
        if format.lower() == 'json':
            return json.dumps(all_rules, indent=2)
        elif format.lower() == 'yaml':
            return yaml.dump(all_rules, default_flow_style=False)
        else:
            raise ValueError(f"Unsupported format: {format}")
    
    def _load_copilot_general_instructions(self) -> List[str]:
        """Load general Copilot instructions."""
        instructions_file = self.repo_path / 'COPILOT_INSTRUCTIONS.md'
        if not instructions_file.exists():
            return []
        
        with open(instructions_file, 'r') as f:
            content = f.read()
        
        # Extract bullet points from markdown
        instructions = []
        for line in content.split('\n'):
            if line.strip().startswith('- '):
                instructions.append(line.strip()[2:])
        
        return instructions
    
    def _load_language_specific_instructions(self, language: str) -> List[str]:
        """Load language-specific security instructions."""
        file_path = self.repo_path / 'secure_coding' / f'{language}.md'
        if not file_path.exists():
            return []
        
        with open(file_path, 'r') as f:
            content = f.read()
        
        # Extract instructions from markdown
        instructions = []
        for line in content.split('\n'):
            if line.strip().startswith(('- ', '* ', '1. ', '2. ', '3. ')):
                instructions.append(line.strip().lstrip('- *123456789. '))
        
        return instructions
    
    def _rule_applies_to_language(self, rule: Dict, language: str) -> bool:
        """Check if a Semgrep rule applies to a specific language."""
        # This is a simplified check - in reality, you'd check the rule's language metadata
        rule_languages = rule.get('languages', [])
        if not rule_languages:
            return True  # Generic rules apply to all languages
        return language in rule_languages
    
    def _get_default_linting_config(self, language: str) -> Dict:
        """Get default linting configuration for a language."""
        defaults = {
            'python': {
                'linter': 'pylint',
                'rules': ['no-hardcoded-passwords', 'secure-random', 'sql-injection-prevention']
            },
            'javascript': {
                'linter': 'eslint',
                'rules': ['no-eval', 'no-implied-eval', 'no-new-func']
            },
            'terraform': {
                'linter': 'tflint',
                'rules': ['enforce-tags', 'secure-s3-buckets', 'require-encryption']
            }
        }
        return defaults.get(language, {'linter': 'generic', 'rules': []})
    
    def _basic_pattern_validation(self, code: str, language: str) -> List[Dict]:
        """Basic pattern-based validation (placeholder for real static analysis)."""
        violations = []
        
        # Example patterns - in reality, use proper static analysis tools
        dangerous_patterns = {
            'python': [
                ('password.*=.*["\'].*["\']', 'Hard-coded password detected'),
                ('exec\\(', 'Use of exec() is dangerous'),
                ('eval\\(', 'Use of eval() is dangerous')
            ],
            'javascript': [
                ('password.*=.*["\'].*["\']', 'Hard-coded password detected'),
                ('eval\\(', 'Use of eval() is dangerous'),
                ('innerHTML.*=', 'Potential XSS vulnerability with innerHTML')
            ]
        }
        
        import re
        patterns = dangerous_patterns.get(language, [])
        
        for pattern, message in patterns:
            if re.search(pattern, code, re.IGNORECASE):
                violations.append({
                    'rule': pattern,
                    'message': message,
                    'severity': 'ERROR'
                })
        
        return violations
    
    def _load_pre_commit_config(self) -> Dict:
        """Load pre-commit configuration."""
        config_file = self.repo_path / 'pre-commit-config.yaml'
        if not config_file.exists():
            return {}
        
        with open(config_file, 'r') as f:
            return yaml.safe_load(f)


# CLI interface for easy consumption by other repositories
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Enterprise Security Rules API')
    parser.add_argument('--action', choices=['copilot', 'semgrep', 'lint', 'validate', 'export'], 
                       required=True, help='Action to perform')
    parser.add_argument('--language', help='Programming language filter')
    parser.add_argument('--code-file', help='Path to code file for validation')
    parser.add_argument('--format', default='yaml', choices=['yaml', 'json'], 
                       help='Export format')
    
    args = parser.parse_args()
    
    api = SecurityRulesAPI()
    
    if args.action == 'copilot':
        result = api.get_copilot_instructions(args.language)
        print(yaml.dump(result, default_flow_style=False))
    
    elif args.action == 'semgrep':
        result = api.get_semgrep_rules(args.language)
        print(yaml.dump(result, default_flow_style=False))
    
    elif args.action == 'lint':
        if not args.language:
            print("Language is required for lint configuration")
            exit(1)
        result = api.get_linting_config(args.language)
        print(json.dumps(result, indent=2))
    
    elif args.action == 'validate':
        if not args.code_file or not args.language:
            print("Both code-file and language are required for validation")
            exit(1)
        
        with open(args.code_file, 'r') as f:
            code = f.read()
        
        result = api.validate_code_against_rules(code, args.language)
        print(json.dumps(result, indent=2))
    
    elif args.action == 'export':
        result = api.export_rules_for_ci_cd(args.format)
        print(result)