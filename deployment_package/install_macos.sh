#!/bin/bash
echo "🍎 Installing Universal Emotional Translator on macOS..."

# Check if Homebrew is installed
if ! command -v brew &> /dev/null; then
    echo "❌ Homebrew not found. Please install Homebrew first:"
    echo "   /bin/bash -c \"\$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\""
    exit 1
fi

# Install system dependencies
echo "📦 Installing system dependencies..."
brew install portaudio espeak cmake

# Create virtual environment
echo "🐍 Creating Python virtual environment..."
python3 -m venv venv_ue_macos
source venv_ue_macos/bin/activate

# Install Python dependencies
echo "📚 Installing Python dependencies..."
pip install --upgrade pip setuptools wheel
pip install -r requirements_macos.txt

echo "✅ Installation complete!"
