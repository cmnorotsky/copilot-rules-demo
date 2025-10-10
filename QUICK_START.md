# Quick Start Reference

## ✅ Correct Repository Information

**Repository Name**: `copilot-rules-demo`  
**Owner**: `cmnorotsky`  
**Full URL**: `https://github.com/cmnorotsky/copilot-rules-demo.git`

## 🚀 Getting Started

### Option 1: Quick Demo
```powershell
git clone https://github.com/cmnorotsky/copilot-rules-demo.git
cd copilot-rules-demo
.\run-demo.ps1
```

### Option 2: Manual Setup  
```powershell
git clone https://github.com/cmnorotsky/copilot-rules-demo.git
cd copilot-rules-demo
.\install.ps1
python demo.py
```

### Option 3: API Server Only
```powershell
git clone https://github.com/cmnorotsky/copilot-rules-demo.git
cd copilot-rules-demo
.\install.ps1
python api/rest_api.py
```

## 📂 Integration Methods

### 1. Git Submodule
```bash
git submodule add https://github.com/cmnorotsky/copilot-rules-demo.git security
```

### 2. Direct Download
```bash
curl https://raw.githubusercontent.com/cmnorotsky/copilot-rules-demo/main/semgrep/rules.yaml -o security-rules.yaml
```

### 3. Client Library  
```bash
curl https://raw.githubusercontent.com/cmnorotsky/copilot-rules-demo/main/client/security_rules_client.py -o security_client.py
python security_client.py --action setup-pre-commit
```

## 🔗 Important URLs

- **Repository**: https://github.com/cmnorotsky/copilot-rules-demo
- **Raw Files**: https://raw.githubusercontent.com/cmnorotsky/copilot-rules-demo/main/
- **Clone URL**: https://github.com/cmnorotsky/copilot-rules-demo.git

---
*Note: If you see references to `security-rules.git` or `your-org/security-rules`, those are outdated placeholders. Always use `copilot-rules-demo` instead.*