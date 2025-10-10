#!/usr/bin/env python3
"""
Enterprise Security Rules Demo Script
This script demonstrates the complete functionality of the Enterprise Security Rules system.
"""

import os
import sys
import time
import subprocess
from pathlib import Path

def print_banner():
    """Print a welcome banner."""
    banner = """
    ╔══════════════════════════════════════════════════════════════╗
    ║         🔒 Enterprise Security Rules Repository 🔒          ║
    ║                                                              ║
    ║  Centralized security standards for enterprise applications  ║
    ╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)

def check_prerequisites():
    """Check if required tools are installed."""
    print("🔍 Checking prerequisites...")
    
    requirements = {
        'python': 'python --version',
        'git': 'git --version',
        'curl': 'curl --version'
    }
    
    missing = []
    for tool, command in requirements.items():
        try:
            result = subprocess.run(command.split(), capture_output=True, text=True, check=True)
            print(f"  ✅ {tool}: Found")
        except (subprocess.CalledProcessError, FileNotFoundError):
            print(f"  ❌ {tool}: Not found")
            missing.append(tool)
    
    if missing:
        print(f"\n⚠️  Missing requirements: {', '.join(missing)}")
        print("Please install the missing tools before continuing.")
        return False
    
    print("✅ All prerequisites satisfied!")
    return True

def setup_environment():
    """Set up the Python environment and install dependencies."""
    print("\n🚀 Setting up environment...")
    
    # Check if virtual environment exists
    if not Path('venv').exists():
        print("  📦 Creating virtual environment...")
        subprocess.run([sys.executable, '-m', 'venv', 'venv'], check=True)
    
    # Install dependencies
    print("  📥 Installing dependencies...")
    if os.name == 'nt':  # Windows
        pip_path = 'venv\\Scripts\\pip.exe'
    else:  # Unix/Linux/Mac
        pip_path = 'venv/bin/pip'
    
    try:
        subprocess.run([pip_path, 'install', '-r', 'requirements.txt'], 
                      check=True, capture_output=True, text=True)
        print("  ✅ Dependencies installed successfully!")
    except subprocess.CalledProcessError as e:
        print(f"  ❌ Failed to install dependencies: {e}")
        print(f"  Error output: {e.stderr}")
        return False
    
    return True

def start_api_server():
    """Start the REST API server."""
    print("\n🌐 Starting Enterprise Security Rules API...")
    
    if os.name == 'nt':  # Windows
        python_path = 'venv\\Scripts\\python.exe'
    else:  # Unix/Linux/Mac
        python_path = 'venv/bin/python'
    
    try:
        # Start the API server in background
        process = subprocess.Popen([python_path, 'api/rest_api.py'])
        
        # Give server time to start
        print("  ⏳ Waiting for server to start...")
        time.sleep(3)
        
        # Check if server is running by making a health check
        try:
            import requests
            response = requests.get('http://localhost:5000/health', timeout=5)
            if response.status_code == 200:
                print("  ✅ API server started successfully!")
                print("  🌐 Server running at: http://localhost:5000")
                return process
            else:
                print(f"  ❌ Server health check failed: {response.status_code}")
        except ImportError:
            print("  ⚠️  Cannot verify server status (requests not installed)")
            print("  🌐 Server should be running at: http://localhost:5000")
            return process
        except Exception as e:
            print(f"  ⚠️  Cannot verify server status: {e}")
            print("  🌐 Server should be running at: http://localhost:5000")
            return process
            
    except Exception as e:
        print(f"  ❌ Failed to start API server: {e}")
        return None

def demonstrate_api_functionality():
    """Demonstrate the API functionality."""
    print("\n📋 Demonstrating API functionality...")
    
    try:
        import requests
        import json
    except ImportError:
        print("  ⚠️  requests library not available, skipping API demo")
        return
    
    base_url = 'http://localhost:5000'
    
    # Test health endpoint
    try:
        response = requests.get(f'{base_url}/health', timeout=5)
        if response.status_code == 200:
            print("  ✅ Health check: PASSED")
        else:
            print(f"  ❌ Health check failed: {response.status_code}")
            return
    except Exception as e:
        print(f"  ❌ Cannot connect to API server: {e}")
        return
    
    # Test Copilot instructions endpoint
    try:
        response = requests.get(f'{base_url}/api/v1/copilot/instructions?language=python', timeout=10)
        if response.status_code == 200:
            data = response.json()
            python_rules = data['data']['languages'].get('python', [])
            print(f"  ✅ Copilot instructions: {len(python_rules)} Python rules loaded")
        else:
            print(f"  ❌ Copilot instructions failed: {response.status_code}")
    except Exception as e:
        print(f"  ⚠️  Copilot instructions test error: {e}")
    
    # Test Semgrep rules endpoint
    try:
        response = requests.get(f'{base_url}/api/v1/semgrep/rules', timeout=10)
        if response.status_code == 200:
            data = response.json()
            rules = data['data'].get('rules', [])
            print(f"  ✅ Semgrep rules: {len(rules)} rules available")
        else:
            print(f"  ❌ Semgrep rules failed: {response.status_code}")
    except Exception as e:
        print(f"  ⚠️  Semgrep rules test error: {e}")
    
    # Test code validation
    try:
        test_code = 'password = "hardcoded123"'
        payload = {
            'code': test_code,
            'language': 'python',
            'filename': 'test.py'
        }
        response = requests.post(f'{base_url}/api/v1/validate', json=payload, timeout=10)
        if response.status_code == 200:
            result = response.json()['data']
            if not result['passed']:
                violations = len(result['violations'])
                print(f"  ✅ Code validation: Detected {violations} security violations (expected)")
            else:
                print("  ⚠️  Code validation: No violations detected (unexpected)")
        else:
            print(f"  ❌ Code validation failed: {response.status_code}")
    except Exception as e:
        print(f"  ⚠️  Code validation test error: {e}")

def demonstrate_cli_tools():
    """Demonstrate command-line tools."""
    print("\n🔧 Demonstrating CLI tools...")
    
    if os.name == 'nt':  # Windows
        python_path = 'venv\\Scripts\\python.exe'
    else:  # Unix/Linux/Mac
        python_path = 'venv/bin/python'
    
    # Test security rules API CLI
    try:
        result = subprocess.run([python_path, 'api/security_rules_api.py', '--action', 'copilot', '--language', 'python'], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            lines = result.stdout.count('\n')
            print(f"  ✅ CLI API: Retrieved Python Copilot rules ({lines} lines)")
        else:
            print(f"  ❌ CLI API failed: {result.stderr}")
    except Exception as e:
        print(f"  ⚠️  CLI API test error: {e}")
    
    # Test client library
    if Path('client/security_rules_client.py').exists():
        try:
            # Note: This would require the API server to be running
            print("  ✅ Client library: Available for integration")
        except Exception as e:
            print(f"  ⚠️  Client library test error: {e}")

def show_integration_examples():
    """Show integration examples."""
    print("\n🔗 Integration Examples:")
    print("  📁 Check the 'integrations/' directory for:")
    print("     • GitHub Actions workflows")
    print("     • Jenkins pipeline examples")  
    print("     • Azure DevOps configurations")
    print("     • Docker integration")
    print("     • Pre-commit hook setups")
    print()
    print("  🌐 API Endpoints available at:")
    print("     • http://localhost:5000/health - Health check")
    print("     • http://localhost:5000/api/v1/copilot/instructions - Copilot rules")
    print("     • http://localhost:5000/api/v1/semgrep/rules - Semgrep rules")
    print("     • http://localhost:5000/api/v1/validate - Code validation")
    print("     • http://localhost:5000/api/v1/rules/summary - Rules summary")

def show_next_steps():
    """Show recommended next steps."""
    print("\n🎯 Next Steps:")
    print("  1. 📖 Read the comprehensive README.md for detailed documentation")
    print("  2. 🔧 Customize security rules in semgrep/rules.yaml for your needs")
    print("  3. 📝 Add language-specific guidelines in secure_coding/ directory") 
    print("  4. 🚀 Deploy the API server to your infrastructure")
    print("  5. 🔗 Integrate with your CI/CD pipelines using examples in integrations/")
    print("  6. 👥 Train your development teams on the new security standards")
    print("  7. 📊 Monitor usage and compliance through API metrics")
    print()
    print("  💡 Pro Tip: Start with a pilot project to validate the integration!")

def main():
    """Main demonstration function."""
    print_banner()
    
    if not check_prerequisites():
        sys.exit(1)
    
    if not setup_environment():
        sys.exit(1)
    
    # Start the API server
    server_process = start_api_server()
    
    try:
        # Demonstrate functionality
        demonstrate_api_functionality()
        demonstrate_cli_tools()
        show_integration_examples()
        show_next_steps()
        
        print("\n🎉 Enterprise Security Rules Demo Complete!")
        print("\nPress Ctrl+C to stop the API server and exit...")
        
        # Keep the script running so the server stays up
        if server_process:
            server_process.wait()
            
    except KeyboardInterrupt:
        print("\n\n👋 Shutting down...")
        if server_process:
            server_process.terminate()
            server_process.wait()
        print("✅ Demo completed successfully!")

if __name__ == "__main__":
    main()