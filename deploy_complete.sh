#!/bin/bash
echo "🚀 UE Translator - Complete System Deployment"

# Install system dependencies
sudo apt update
sudo apt install -y python3-tk python3-dev tk-dev
sudo apt install -y tightvncserver xfce4-session
sudo apt install -y pulseaudio alsa-utils

# Create virtual environment
python3 -m venv venv_ue_complete
source venv_ue_complete/bin/activate

# Install Python packages
pip install --upgrade pip setuptools wheel
pip install torch torchaudio transformers
pip install pyaudio librosa soundfile
pip install langchain langchain-community langchain-core

echo "✅ System ready!"
echo "🚀 Run: source venv_ue_complete/bin/activate && cd src && python3 ui/dynamic_kiosk_app.py"
