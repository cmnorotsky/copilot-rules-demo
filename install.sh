#!/usr/bin/env bash
# Installation script for Enterprise Security Rules API
# This script sets up the necessary dependencies and environment

echo "Installing Enterprise Security Rules API..."

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python -m venv venv
fi

# Activate virtual environment
source venv/bin/activate 2>/dev/null || venv\Scripts\activate

# Install Python dependencies
echo "Installing Python dependencies..."
pip install -r requirements.txt

# Create necessary directories
mkdir -p logs
mkdir -p config

# Copy example configuration
if [ ! -f "config/api.env" ]; then
    echo "Creating default configuration..."
    cat > config/api.env << EOF
# Enterprise Security Rules API Configuration
PORT=5000
DEBUG=false
LOG_LEVEL=INFO
CORS_ORIGINS=*
API_KEY_REQUIRED=false
EOF
fi

echo "Installation complete!"
echo ""
echo "To start the API server:"
echo "  source venv/bin/activate  # On Windows: venv\\Scripts\\activate"
echo "  python api/rest_api.py"
echo ""
echo "API will be available at: http://localhost:5000"
echo "Health check: http://localhost:5000/health"
echo "API documentation: http://localhost:5000/api/v1/rules/summary"