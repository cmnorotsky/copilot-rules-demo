#!/usr/bin/env python3
"""
REST API for Enterprise Security Rules
Provides HTTP endpoints for other applications to consume security rules and standards.
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
import logging
import os
from security_rules_api import SecurityRulesAPI

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)  # Enable CORS for cross-origin requests

# Initialize the Security Rules API
security_api = SecurityRulesAPI()

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({'status': 'healthy', 'service': 'enterprise-security-rules'})

@app.route('/api/v1/copilot/instructions', methods=['GET'])
def get_copilot_instructions():
    """
    Get Copilot instructions for secure coding.
    
    Query Parameters:
        language (optional): Filter by programming language
    """
    try:
        language = request.args.get('language')
        instructions = security_api.get_copilot_instructions(language)
        return jsonify({
            'success': True,
            'data': instructions,
            'language_filter': language
        })
    except Exception as e:
        logger.error(f"Error fetching Copilot instructions: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/v1/semgrep/rules', methods=['GET'])
def get_semgrep_rules():
    """
    Get Semgrep rules for static analysis.
    
    Query Parameters:
        language (optional): Filter by programming language
        format (optional): Response format (yaml, json)
    """
    try:
        language = request.args.get('language')
        format_type = request.args.get('format', 'json')
        
        rules = security_api.get_semgrep_rules(language)
        
        if format_type.lower() == 'yaml':
            import yaml
            return yaml.dump(rules, default_flow_style=False), 200, {'Content-Type': 'text/yaml'}
        
        return jsonify({
            'success': True,
            'data': rules,
            'language_filter': language
        })
    except Exception as e:
        logger.error(f"Error fetching Semgrep rules: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/v1/linting/config/<language>', methods=['GET'])
def get_linting_config(language):
    """
    Get linting configuration for a specific language.
    
    Path Parameters:
        language: Programming language (python, javascript, terraform, etc.)
    """
    try:
        config = security_api.get_linting_config(language)
        return jsonify({
            'success': True,
            'data': config,
            'language': language
        })
    except Exception as e:
        logger.error(f"Error fetching linting config for {language}: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/v1/validate', methods=['POST'])
def validate_code():
    """
    Validate code against enterprise security rules.
    
    Request Body:
        {
            "code": "string",
            "language": "string",
            "filename": "string" (optional)
        }
    """
    try:
        data = request.get_json()
        
        if not data or 'code' not in data or 'language' not in data:
            return jsonify({
                'success': False,
                'error': 'Missing required fields: code and language'
            }), 400
        
        code = data['code']
        language = data['language']
        filename = data.get('filename', 'unknown')
        
        validation_result = security_api.validate_code_against_rules(code, language)
        validation_result['filename'] = filename
        
        return jsonify({
            'success': True,
            'data': validation_result
        })
    except Exception as e:
        logger.error(f"Error validating code: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/v1/export/rules', methods=['GET'])
def export_rules():
    """
    Export all rules in various formats for CI/CD integration.
    
    Query Parameters:
        format: Export format (yaml, json, sarif)
    """
    try:
        format_type = request.args.get('format', 'yaml')
        
        exported_rules = security_api.export_rules_for_ci_cd(format_type)
        
        content_types = {
            'yaml': 'text/yaml',
            'json': 'application/json',
            'sarif': 'application/sarif+json'
        }
        
        return exported_rules, 200, {'Content-Type': content_types.get(format_type, 'text/plain')}
    except ValueError as e:
        return jsonify({'success': False, 'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Error exporting rules: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/v1/rules/summary', methods=['GET'])
def get_rules_summary():
    """
    Get a summary of all available rules and configurations.
    """
    try:
        summary = {
            'copilot_instructions': {
                'general_rules_count': len(security_api.get_copilot_instructions()['general']),
                'supported_languages': list(security_api.get_copilot_instructions()['languages'].keys())
            },
            'semgrep_rules': {
                'total_rules': len(security_api.get_semgrep_rules().get('rules', [])),
                'languages_supported': ['python', 'javascript', 'terraform', 'go', 'java', 'csharp']
            },
            'linting_configs': {
                'supported_languages': ['python', 'javascript', 'terraform', 'go', 'java', 'csharp']
            },
            'api_version': '1.0.0',
            'last_updated': '2024-10-10'
        }
        
        return jsonify({
            'success': True,
            'data': summary
        })
    except Exception as e:
        logger.error(f"Error generating rules summary: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/v1/integration/examples', methods=['GET'])
def get_integration_examples():
    """
    Get examples of how to integrate these rules into different CI/CD systems.
    """
    examples = {
        'github_actions': {
            'workflow_file': '.github/workflows/security-scan.yml',
            'example': '''
name: Security Scan
on: [push, pull_request]
jobs:
  security:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Fetch Security Rules
        run: |
          curl -H "Accept: application/json" \\
               "${{ secrets.SECURITY_RULES_API_URL }}/api/v1/semgrep/rules" \\
               -o semgrep-rules.json
      - name: Run Semgrep
        uses: returntocorp/semgrep-action@v1
        with:
          config: semgrep-rules.json
            '''
        },
        'jenkins': {
            'pipeline_stage': '''
stage('Security Scan') {
    steps {
        script {
            // Fetch rules from enterprise repository
            sh "curl -o semgrep-rules.yaml $SECURITY_RULES_API/api/v1/export/rules?format=yaml"
            
            // Run security validation
            sh "semgrep --config semgrep-rules.yaml src/"
        }
    }
}
            '''
        },
        'azure_devops': {
            'pipeline_task': '''
- task: Bash@3
  displayName: 'Fetch Security Rules'
  inputs:
    targetType: 'inline'
    script: |
      curl -H "Accept: application/json" \\
           "$(SECURITY_RULES_API_URL)/api/v1/semgrep/rules" \\
           -o $(Agent.TempDirectory)/semgrep-rules.json

- task: Bash@3
  displayName: 'Run Security Scan'
  inputs:
    targetType: 'inline'
    script: |
      semgrep --config $(Agent.TempDirectory)/semgrep-rules.json src/
            '''
        },
        'pre_commit_hook': {
            'config': '''
# Add to .pre-commit-config.yaml
repos:
  - repo: local
    hooks:
      - id: enterprise-security-rules
        name: Enterprise Security Rules
        entry: bash -c 'curl -s $SECURITY_RULES_API/api/v1/validate -X POST -H "Content-Type: application/json" -d "{\\\"code\\\":\\\"$(cat $1)\\\",\\\"language\\\":\\\"python\\\"}" | jq -e .data.passed'
        language: system
        files: \\.py$
            '''
        }
    }
    
    return jsonify({
        'success': True,
        'data': examples
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('DEBUG', 'False').lower() == 'true'
    
    logger.info(f"Starting Enterprise Security Rules API on port {port}")
    app.run(host='0.0.0.0', port=port, debug=debug)