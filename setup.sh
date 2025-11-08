#!/bin/bash
# All-Over Print Design Studio - Setup Script
# This script automates the setup process for the AOP design application

set -e  # Exit on error

echo "╔════════════════════════════════════════════════════════════╗"
echo "║   All-Over Print Design Studio - Automated Setup          ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check Python installation
echo "→ Checking Python installation..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo -e "${GREEN}✓${NC} Found: $PYTHON_VERSION"
else
    echo -e "${RED}✗${NC} Python 3 not found. Please install Python 3.8 or higher."
    exit 1
fi

# Check pip installation
echo ""
echo "→ Checking pip installation..."
if command -v pip3 &> /dev/null; then
    PIP_VERSION=$(pip3 --version)
    echo -e "${GREEN}✓${NC} Found: pip"
else
    echo -e "${RED}✗${NC} pip not found. Installing pip..."
    python3 -m ensurepip --upgrade
fi

# Create necessary directories
echo ""
echo "→ Creating required directories..."
directories=("uploads" "output" "templates/garments" "static/css" "static/js" "demo_output")

for dir in "${directories[@]}"; do
    if [ ! -d "$dir" ]; then
        mkdir -p "$dir"
        echo -e "${GREEN}✓${NC} Created: $dir/"
    else
        echo -e "${YELLOW}→${NC} Already exists: $dir/"
    fi
done

# Install Python dependencies
echo ""
echo "→ Installing Python dependencies..."
echo "  This may take a few minutes..."
if pip3 install -r requirements.txt --quiet; then
    echo -e "${GREEN}✓${NC} All dependencies installed successfully"
else
    echo -e "${RED}✗${NC} Failed to install some dependencies"
    echo "  Try running: pip3 install -r requirements.txt"
    exit 1
fi

# Verify critical imports
echo ""
echo "→ Verifying installation..."
python3 << EOF
import sys
errors = []

try:
    import flask
    print("${GREEN}✓${NC} Flask: OK")
except ImportError:
    errors.append("flask")
    print("${RED}✗${NC} Flask: Missing")

try:
    import PIL
    print("${GREEN}✓${NC} Pillow: OK")
except ImportError:
    errors.append("Pillow")
    print("${RED}✗${NC} Pillow: Missing")

try:
    import numpy
    print("${GREEN}✓${NC} NumPy: OK")
except ImportError:
    errors.append("numpy")
    print("${RED}✗${NC} NumPy: Missing")

try:
    import cv2
    print("${GREEN}✓${NC} OpenCV: OK")
except ImportError:
    errors.append("opencv-python")
    print("${RED}✗${NC} OpenCV: Missing")

try:
    import sklearn
    print("${GREEN}✓${NC} scikit-learn: OK")
except ImportError:
    errors.append("scikit-learn")
    print("${RED}✗${NC} scikit-learn: Missing")

if errors:
    print(f"\n${RED}✗${NC} Missing packages: {', '.join(errors)}")
    sys.exit(1)
EOF

if [ $? -ne 0 ]; then
    echo ""
    echo -e "${RED}✗${NC} Some dependencies failed to import"
    echo "  Try reinstalling: pip3 install -r requirements.txt --force-reinstall"
    exit 1
fi

# Check if all required files exist
echo ""
echo "→ Verifying application files..."
required_files=("app.py" "demo.py" "requirements.txt" "garment_templates.json" "templates/index.html" "static/css/style.css" "static/js/app.js")

all_files_exist=true
for file in "${required_files[@]}"; do
    if [ -f "$file" ]; then
        echo -e "${GREEN}✓${NC} Found: $file"
    else
        echo -e "${RED}✗${NC} Missing: $file"
        all_files_exist=false
    fi
done

if [ "$all_files_exist" = false ]; then
    echo ""
    echo -e "${RED}✗${NC} Some required files are missing"
    exit 1
fi

# Success message
echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║                  ✓ SETUP COMPLETE!                         ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""
echo "Your All-Over Print Design Studio is ready to use!"
echo ""
echo "Next steps:"
echo "  1. Run the demo:       ${GREEN}python3 demo.py${NC}"
echo "  2. Start the web app:  ${GREEN}python3 app.py${NC}"
echo "  3. Open browser:       ${GREEN}http://localhost:5000${NC}"
echo ""
echo "For detailed documentation, see: README.md"
echo "For quick start guide, see: QUICK_START.md"
echo ""
echo "Happy designing! 🎨👕"
echo ""
