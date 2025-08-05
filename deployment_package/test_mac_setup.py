#!/usr/bin/env python3
"""
Quick test script for Mac setup
"""
import sys
import os
from pathlib import Path

def test_mac_setup():
    print("🍎 Testing Mac Setup for UE Translator")
    print("=" * 50)
    
    # Check Python version
    print(f"Python version: {sys.version}")
    
    # Check if we're in the right directory
    current_dir = Path.cwd()
    print(f"Current directory: {current_dir}")
    
    # Check for required files
    required_files = [
        "install_macos.sh",
        "run_ue_translator.sh", 
        "requirements_macos.txt",
        "src/ui/dynamic_kiosk_app.py"
    ]
    
    print("\n📁 Checking required files:")
    all_good = True
    for file in required_files:
        if Path(file).exists():
            print(f"✅ {file}")
        else:
            print(f"❌ {file} - MISSING")
            all_good = False
    
    # Check permissions
    scripts = ["install_macos.sh", "run_ue_translator.sh"]
    print("\n🔧 Checking script permissions:")
    for script in scripts:
        script_path = Path(script)
        if script_path.exists():
            if os.access(script_path, os.X_OK):
                print(f"✅ {script} - Executable")
            else:
                print(f"⚠️  {script} - Not executable (run: chmod +x {script})")
        
    if all_good:
        print("\n🚀 Ready for Mac installation!")
        print("Next steps:")
        print("1. ./install_macos.sh")
        print("2. ./run_ue_translator.sh")
    else:
        print("\n❌ Some files missing. Check package integrity.")
    
    return all_good

if __name__ == "__main__":
    test_mac_setup()
