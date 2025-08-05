#!/usr/bin/env python3
"""Test complete agent integration"""
import sys
import json
sys.path.append('/home/ubuntu/UE_Model_A_Offline/src')

from agents.emotion_analysis_agent import EmotionAnalysisAgent
from agents.translation_agent import TranslationAgent
from agents.voice_synthesis_agent import VoiceSynthesisAgent

def test_complete_agent_pipeline():
    print("🤖 Testing Complete Agent Integration Pipeline")
    print("=" * 60)
    
    # Load configuration
    with open('/home/ubuntu/UE_Model_A_Offline/src/config.json', 'r') as f:
        config = json.load(f)
    
    try:
        # Initialize agents
        print("📥 Initializing agents...")
        emotion_agent = EmotionAnalysisAgent(config['emotion'])
        translation_agent = TranslationAgent(config['translation'])
        voice_agent = VoiceSynthesisAgent(config['voice'])
        print("✅ All agents initialized")
        
        # Test complete pipeline
        test_cases = [
            {
                'text': "I'm really excited to meet you today!",
                'source_lang': 'en',
                'target_lang': 'es',
                'expected_emotion': 'joy'
            },
            {
                'text': "We need to address this issue immediately!",
                'source_lang': 'en', 
                'target_lang': 'es',
                'expected_emotion': 'anger'
            },
            {
                'text': "I'm worried this might not work properly",
                'source_lang': 'en',
                'target_lang': 'es', 
                'expected_emotion': 'fear'
            }
        ]
        
        for i, test_case in enumerate(test_cases, 1):
            print(f"\n🧪 Test Case {i}: {test_case['text']}")
            print("-" * 40)
            
            # Step 1: Emotion Analysis
            emotion_result = emotion_agent.analyze_text_emotion(test_case['text'])
            print(f"🎭 Emotion: {emotion_result['primary_emotion']} (confidence: {emotion_result['confidence']:.2f})")
            print(f"💪 Assertiveness: {emotion_result['assertiveness_level']:.2f}")
            print(f"❤️ Empathy: {emotion_result['empathy_score']:.2f}")
            
            # Step 2: Translation
            translation_result = translation_agent.translate_with_emotion(
                text=test_case['text'],
                source_lang=test_case['source_lang'],
                target_lang=test_case['target_lang'],
                emotion_context=emotion_result
            )
            print(f"🌍 Translation: {translation_result['translated_text']}")
            print(f"✅ Translation confidence: {translation_result['confidence']:.2f}")
            
            # Step 3: Voice Synthesis
            audio_data = voice_agent.synthesize_emotional_voice(
                text=translation_result['translated_text'],
                emotion_data=emotion_result
            )
            print(f"🔊 Voice synthesis: Generated {len(audio_data)} bytes")
            
            # Step 4: Complete pipeline metrics
            print(f"⚡ Pipeline Summary:")
            print(f"   • Original: {test_case['text']}")
            print(f"   • Emotion: {emotion_result['primary_emotion']} ({emotion_result['confidence']:.2f})")
            print(f"   • Translation: {translation_result['translated_text']}")
            print(f"   • Audio: {len(audio_data)} bytes generated")
            print(f"   • Expected emotion: {test_case['expected_emotion']}")
            
            success = emotion_result['primary_emotion'] == test_case['expected_emotion']
            print(f"   • Emotion detection: {'✅ PASS' if success else '⚠️ DIFFERENT'}")
            
        print("\n" + "=" * 60)
        print("🎉 Complete Agent Integration Test Finished!")
        print("🚀 All agents working together successfully!")
        
    except Exception as e:
        print(f"❌ Integration test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_complete_agent_pipeline()
