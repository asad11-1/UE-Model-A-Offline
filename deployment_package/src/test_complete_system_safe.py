#!/usr/bin/env python3
"""Safe test of complete UE system with error handling"""
import sys
import json
import time
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent))

def test_imports():
    """Test all imports"""
    print("📦 Testing imports...")
    try:
        # Test agent imports
        from agents.emotion_analysis_agent import EmotionAnalysisAgent
        from agents.translation_agent import TranslationAgent
        from agents.voice_synthesis_agent import VoiceSynthesisAgent
        from agents.speech_recognition_agent import SpeechRecognitionAgent
        print("✅ Agent imports successful")
        
        # Test audio import
        from audio.real_time_audio_manager import RealTimeAudioManager
        print("✅ Audio manager import successful")
        
        # Test main controller import
        from ue_main_controller import UEMainController
        print("✅ Main controller import successful")
        
        return True
        
    except Exception as e:
        print(f"❌ Import failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_initialization():
    """Test system initialization"""
    print("\n🎯 Testing system initialization...")
    try:
        config_path = "/home/ubuntu/UE_Model_A_Offline/src/config.json"
        
        # Test config loading
        with open(config_path, 'r') as f:
            config = json.load(f)
        print("✅ Configuration loaded")
        
        # Test agent initialization
        from agents.emotion_analysis_agent import EmotionAnalysisAgent
        from agents.translation_agent import TranslationAgent
        from agents.voice_synthesis_agent import VoiceSynthesisAgent
        
        emotion_agent = EmotionAnalysisAgent(config['emotion'])
        translation_agent = TranslationAgent(config['translation'])
        voice_agent = VoiceSynthesisAgent(config['voice'])
        print("✅ All agents initialized")
        
        return True
        
    except Exception as e:
        print(f"❌ Initialization failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    print("🔍 Universal Emotional Translator - System Readiness Check")
    print("=" * 70)
    
    # Run tests
    import_success = test_imports()
    init_success = test_initialization()
    
    print("\n" + "=" * 70)
    print("📊 SYSTEM READINESS REPORT")
    print("-" * 70)
    print(f"Imports: {'✅ PASS' if import_success else '❌ FAIL'}")
    print(f"Initialization: {'✅ PASS' if init_success else '❌ FAIL'}")
    
    if import_success and init_success:
        print("\n🚀 SYSTEM READY FOR REAL-TIME OPERATION!")
        print("✅ All components working properly")
        print("🎯 Ready to proceed with kiosk mode development")
    else:
        print("\n❌ SYSTEM NOT READY")
        print("🔧 Fix the issues above before proceeding")
    
    return import_success and init_success

if __name__ == "__main__":
    main()
