#!/bin/bash
echo "🚀 Starting UE Translator Complete System..."

# Activate virtual environment
source venv_ue_complete/bin/activate

# Set display for GUI
export DISPLAY=${DISPLAY:-:1}

# Start the GUI application
cd src
python3 ui/dynamic_kiosk_app.py
