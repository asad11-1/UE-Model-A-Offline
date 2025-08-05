#!/bin/bash
echo "🚀 Installing Universal Emotional Translator - Complete System"

# Update system
sudo apt update
sudo apt install -y build-essential cmake git wget curl python3-dev python3-venv python3-pip
sudo apt install -y portaudio19-dev alsa-utils pulseaudio libpulse-dev libasound2-dev
sudo apt install -y ffmpeg libavcodec-dev libavformat-dev python3-tk espeak espeak-data
sudo apt install -y libespeak-dev sox libsox-fmt-all pkg-config libffi-dev tightvncserver

# Create virtual environment
python3 -m venv venv_ue_complete
source venv_ue_complete/bin/activate

# Install Python dependencies
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt

echo "✅ Installation complete!"
echo "🚀 Run with: ./run_complete.sh"
