#!/bin/bash
echo "🚀 Starting Universal Emotional Translator..."

# Detect platform
if [[ "$OSTYPE" == "darwin"* ]]; then
    VENV_PATH="venv_ue_macos"
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    VENV_PATH="venv_ue_linux"
else
    echo "❌ Unsupported platform: $OSTYPE"
    exit 1
fi

# Activate virtual environment
if [ -d "$VENV_PATH" ]; then
    source $VENV_PATH/bin/activate
    echo "✅ Virtual environment activated"
else
    echo "❌ Virtual environment not found. Run install script first."
    exit 1
fi

# Run the application
python3 src/ui/dynamic_kiosk_app.py
