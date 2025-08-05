#!/bin/bash
echo "🧪 Testing Universal Emotional Translator System..."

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
    echo "❌ Virtual environment not found. Run installation script first."
    exit 1
fi

# Set Python path
export PYTHONPATH="$PWD/src:$PYTHONPATH"

# Run system tests
echo "🔍 Running system tests..."
python3 src/test_system_without_audio.py

echo "🔍 Running readiness check..."
python3 src/test_complete_system_safe.py
