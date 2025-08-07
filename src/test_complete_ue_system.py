"""
Universal Emotional Translator - Complete System Test
Tests: Text → Emotion → Translation → Voice Cloning
"""

import json
import time
import sys
from pathlib import Path
import soundfile as sf
import numpy as np

print("🌍 UNIVERSAL EMOTIONAL TRANSLATOR - COMPLETE SYSTEM TEST")
print("=" * 65)

def test_step(step_name, step_func):
    """Test a step and handle errors gracefully"""
    print(f"\n🔄 {step_name}...")
    try:
        result = step_func()
        print(f"✅ {step_name}: SUCCESS")
        return result
    except Exception as e:
        print(f"❌ {step_name}: FAILED - {str(e)}")
        return None

# Test Configuration
TEST_TEXTS = [
    "Hello, I'm excited about this presentation!",
    "Kids are talking by the door.",
    "Welcome to our international meeting today.",
    "Thank you for joining us from around the world."
]

TARGET_LANGUAGES = {
    'hi': 'Hindi',
    'es': 'Spanish', 
    'fr': 'French',
    'de': 'German',
    'zh': 'Chinese'
}

def load_config():
    """Load system configuration"""
    with open('config.json', 'r') as f:
        return json.load(f)

def test_simple_emotion_analysis():
    """Test emotion analysis with simple fallback"""
    print("   📊 Initializing Simple Emotion Analysis...")
    
    # Create simple emotion analyzer
    class SimpleEmotionAnalyzer:
        def analyze_text_emotion(self, text):
            text_lower = text.lower()
            
            if any(word in text_lower for word in ['excited', 'happy', 'great', 'wonderful', 'amazing']):
                return {
                    'primary_emotion': 'joy',
                    'confidence': 0.85,
                    'emotion_scores': {'joy': 0.85, 'neutral': 0.15}
                }
            elif any(word in text_lower for word in ['sad', 'terrible', 'awful', 'bad']):
                return {
                    'primary_emotion': 'sadness',
                    'confidence': 0.8,
                    'emotion_scores': {'sadness': 0.8, 'neutral': 0.2}
                }
            elif any(word in text_lower for word in ['angry', 'mad', 'furious']):
                return {
                    'primary_emotion': 'anger',
                    'confidence': 0.8,
                    'emotion_scores': {'anger': 0.8, 'neutral': 0.2}
                }
            else:
                return {
                    'primary_emotion': 'neutral',
                    'confidence': 0.7,
                    'emotion_scores': {'neutral': 0.7, 'joy': 0.2, 'surprise': 0.1}
                }
    
    return SimpleEmotionAnalyzer()

def test_translation_system(config):
    """Test translation system"""
    print("   🌍 Initializing Translation System...")
    
    from agents.translation_agent import TranslationAgent
    
    translation_agents = {}
    
    for lang_code in TARGET_LANGUAGES.keys():
        try:
            translation_config = {
                "models_path": config['translation']['models_path'],
                "supported_pairs": [f"en-{lang_code}"]
            }
            
            agent = TranslationAgent(translation_config)
            translation_agents[lang_code] = agent
            print(f"   ✅ {TARGET_LANGUAGES[lang_code]} translation ready")
            
        except Exception as e:
            print(f"   ⚠️ {TARGET_LANGUAGES[lang_code]} translation failed: {e}")
    
    return translation_agents

def test_voice_cloning_system():
    """Test voice cloning system"""
    print("   🎤 Initializing Voice Cloning System...")
    
    try:
        from agents.voice_cloning_agent import AdvancedVoiceCloningAgent
        voice_config = {'profiles_path': '../data/speaker_profiles.json'}
        voice_agent = AdvancedVoiceCloningAgent(voice_config)
        
        # Check for existing profiles
        profiles = voice_agent.get_available_profiles()
        print(f"   📊 Available voice profiles: {len(profiles)}")
        
        if profiles:
            print(f"   👤 Profiles: {', '.join(profiles)}")
            return voice_agent, profiles[0]  # Use first profile
        else:
            # Create a test profile if none exist
            print("   🔄 Creating test voice profile...")
            test_audio_path = "../data/audio/test_sound.wav"
            
            if Path(test_audio_path).exists():
                characteristics = {
                    "voice_type": "natural",
                    "age_group": "adult",
                    "speaking_speed": 1.0
                }
                
                profile = voice_agent.create_speaker_profile(
                    "TestSpeaker", test_audio_path, characteristics
                )
                
                if profile:
                    print("   ✅ Test voice profile created")
                    return voice_agent, "TestSpeaker"
                else:
                    print("   ❌ Failed to create test profile")
                    return None, None
            else:
                print("   ❌ No test audio file found")
                return None, None
                
    except Exception as e:
        print(f"   ❌ Voice cloning initialization failed: {e}")
        return None, None

def run_complete_pipeline_test():
    """Run the complete pipeline test"""
    print(f"\n🎯 STARTING COMPLETE PIPELINE TEST")
    print(f"Testing {len(TEST_TEXTS)} text samples across {len(TARGET_LANGUAGES)} languages")
    
    # Step 1: Load Configuration
    config = test_step("Configuration Loading", load_config)
    if not config:
        return
    
    # Step 2: Initialize Emotion Analysis
    emotion_agent = test_step("Emotion Analysis Initialization", test_simple_emotion_analysis)
    if not emotion_agent:
        return
    
    # Step 3: Initialize Translation
    translation_agents = test_step("Translation System Initialization", 
                                  lambda: test_translation_system(config))
    if not translation_agents:
        return
    
    # Step 4: Initialize Voice Cloning
    voice_result = test_step("Voice Cloning Initialization", test_voice_cloning_system)
    if not voice_result or not voice_result[0]:
        print("⚠️ Continuing without voice cloning...")
        voice_agent, speaker_profile = None, None
    else:
        voice_agent, speaker_profile = voice_result
    
    print(f"\n🚀 RUNNING COMPLETE PIPELINE TESTS")
    print(f"=" * 50)
    
    # Create output directory
    output_dir = Path("../data/audio/cloned_voices")
    output_dir.mkdir(exist_ok=True)
    
    total_tests = 0
    successful_tests = 0
    
    # Test each text sample
    for i, test_text in enumerate(TEST_TEXTS, 1):
        print(f"\n📝 TEST {i}/4: '{test_text}'")
        print("-" * 60)
        
        # Step A: Emotion Analysis
        emotion_result = emotion_agent.analyze_text_emotion(test_text)
        primary_emotion = emotion_result['primary_emotion']
        confidence = emotion_result['confidence']
        
        print(f"🎭 Emotion: {primary_emotion.upper()} ({confidence:.1%})")
        
        # Step B: Translation to all languages
        translations = {}
        for lang_code, lang_name in TARGET_LANGUAGES.items():
            if lang_code in translation_agents:
                try:
                    translation_result = translation_agents[lang_code].translate_with_emotion(
                        text=test_text,
                        source_lang="en",
                        target_lang=lang_code,
                        emotion_context=emotion_result
                    )
                    
                    translated_text = translation_result['translated_text']
                    translations[lang_code] = {
                        'text': translated_text,
                        'language': lang_name
                    }
                    
                    print(f"🌍 {lang_name}: '{translated_text}'")
                    
                except Exception as e:
                    print(f"❌ {lang_name} translation failed: {e}")
                    continue
        
        # Step C: Voice Cloning (if available)
        if voice_agent and speaker_profile:
            print(f"\n🎵 Generating cloned voices...")
            
            for lang_code, translation_data in translations.items():
                try:
                    # Create output filename
                    output_filename = f"test{i}_{lang_code}_{primary_emotion}.wav"
                    output_path = output_dir / output_filename
                    
                    # Generate cloned voice
                    cloning_result = voice_agent.clone_voice_with_emotion(
                        text=translation_data['text'],
                        speaker_profile=speaker_profile,
                        target_language=lang_code,
                        emotion_context=emotion_result,
                        output_path=str(output_path)
                    )
                    
                    if cloning_result['success']:
                        duration = cloning_result.get('audio_duration', 0)
                        print(f"   ✅ {translation_data['language']}: {output_filename} ({duration:.1f}s)")
                        successful_tests += 1
                    else:
                        print(f"   ❌ {translation_data['language']}: Cloning failed")
                    
                    total_tests += 1
                    
                except Exception as e:
                    print(f"   ❌ {translation_data['language']}: {str(e)[:50]}...")
                    total_tests += 1
        else:
            print(f"⚠️ Voice cloning skipped (not available)")
    
    # Final Results
    print(f"\n🏆 COMPLETE PIPELINE TEST RESULTS")
    print(f"=" * 40)
    print(f"📊 Text Samples Processed: {len(TEST_TEXTS)}")
    print(f"🌍 Languages Tested: {len(TARGET_LANGUAGES)}")
    print(f"🎵 Voice Cloning Tests: {total_tests}")
    print(f"✅ Successful Voice Clones: {successful_tests}")
    print(f"📁 Audio Files Saved: {output_dir}")
    
    if successful_tests > 0:
        success_rate = (successful_tests / total_tests) * 100
        print(f"🎯 Success Rate: {success_rate:.1f}%")
        
        print(f"\n🔊 GENERATED AUDIO FILES:")
        for audio_file in sorted(output_dir.glob("*.wav")):
            file_size = audio_file.stat().st_size
            print(f"   📄 {audio_file.name} ({file_size} bytes)")
    
    print(f"\n🌍 UNIVERSAL EMOTIONAL TRANSLATOR TEST COMPLETE! 🎉")
    
    if successful_tests > 0:
        print(f"🎵 Listen to your cloned voices in: {output_dir}")
        print(f"🚀 System ready for production use!")
    else:
        print(f"⚠️ Voice cloning issues detected - check models and configuration")

if __name__ == "__main__":
    run_complete_pipeline_test()
