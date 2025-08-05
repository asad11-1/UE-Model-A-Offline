#!/usr/bin/env python3
"""Test the complete real-time UE system"""
import sys
import time
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent))

from ue_main_controller import UEMainController

def test_complete_system():
    print("🧪 Testing Complete Real-Time UE System")
    print("=" * 60)
    
    config_path = "/home/ubuntu/UE_Model_A_Offline/src/config.json"
    
    try:
        # Initialize system
        print("🎯 Initializing UE Main Controller...")
        ue_controller = UEMainController(config_path)
        
        print("✅ System initialized successfully!")
        print("\n🎤 System ready for real-time translation")
        print("👄 The system will listen for voice input...")
        print("🗣️  Say something in English, it will translate to Spanish")
        print("⏰ Test will run for 30 seconds")
        print("🛑 Press Ctrl+C to stop early")
        
        # Start real-time translation
        ue_controller.start_real_time_translation()
        
    except KeyboardInterrupt:
        print("\n🛑 Test stopped by user")
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if 'ue_controller' in locals():
            ue_controller.cleanup()

if __name__ == "__main__":
    test_complete_system()
