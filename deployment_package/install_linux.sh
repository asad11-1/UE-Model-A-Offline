#!/bin/bash
echo "🐧 Installing Universal Emotional Translator on Linux..."

# Install system dependencies
echo "📦 Installing system dependencies..."
sudo apt update && sudo apt install -y \
    build-essential cmake git \
    portaudio19-dev alsa-utils \
    python3-dev python3-venv python3-pip \
    espeak espeak-data

# Create virtual environment
echo "🐍 Creating Python virtual environment..."
python3 -m venv venv_ue_linux
source venv_ue_linux/bin/activate

# Install Python dependencies
echo "📚 Installing Python dependencies..."
pip install --upgrade pip setuptools wheel
pip install -r requirements_linux.txt

echo "✅ Installation complete!"
