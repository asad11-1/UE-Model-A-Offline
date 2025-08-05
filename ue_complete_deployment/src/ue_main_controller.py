"""
Universal Emotional Translator - Main System Controller
Real-time integration of all components
"""
import sys
import json
import time
import threading
from pathlib import Path
from typing import Dict, Any, Optional

# Add src to path
sys.path.append(str(Path(__file__).parent))

from audio.real_time_audio_manager import RealTimeAudioManager
from agents.emotion_analysis_agent import EmotionAnalysisAgent
from agents.translation_agent import TranslationAgent
from agents.voice_synthesis_agent import VoiceSynthesisAgent
from agents.speech_recognition_agent import SpeechRecognitionAgent

class UEMainController:
    """Main controller for Universal Emotional Translator"""
    
    def __init__(self, config_path: str):
        self.config_path = config_path
        self.config = self._load_config()
        
        # System state
        self.is_running = False
        self.current_user_profile = self.config['user_profiles']['default_profile']
        self.session_stats = {
            'translations_count': 0,
            'average_latency': 0.0,
            'emotion_accuracy': 0.0,
            'session_start': None
        }
        
        # Initialize components
        self._initialize_agents()
        self._initialize_audio_manager()
        
        print("🎯 Universal Emotional Translator initialized")
        self._print_system_status()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load system configuration"""
        with open(self.config_path, 'r') as f:
            return json.load(f)
    
    def _initialize_agents(self):
        """Initialize all AI agents"""
        print("🤖 Initializing AI agents...")
        
        try:
            # Initialize agents
            self.speech_agent = SpeechRecognitionAgent(self.config['whisper'])
            self.emotion_agent = EmotionAnalysisAgent(self.config['emotion'])
            self.translation_agent = TranslationAgent(self.config['translation'])
            self.voice_agent = VoiceSynthesisAgent(self.config['voice'])
            
            print("✅ All AI agents initialized successfully")
            
        except Exception as e:
            print(f"❌ Failed to initialize agents: {e}")
            raise
    
    def _initialize_audio_manager(self):
        """Initialize audio input/output manager"""
        print("🎤 Initializing audio manager...")
        
        self.audio_manager = RealTimeAudioManager(self.config['audio'])
        self.audio_manager.set_audio_callback(self._process_audio_input)
        
        print("✅ Audio manager initialized")
    
    def _process_audio_input(self, audio_data: bytes):
        """Main processing pipeline for audio input"""
        start_time = time.time()
        
        try:
            print(f"🎵 Processing audio input ({len(audio_data)} bytes)...")
            
            # Step 1: Speech Recognition
            print("🎤 Step 1: Speech recognition...")
            speech_result = self.speech_agent.transcribe(audio_data)
            
            if not speech_result.get('text'):
                print("❌ No speech detected, skipping...")
                return
            
            original_text = speech_result['text']
            print(f"📝 Transcribed: '{original_text}'")
            
            # Step 2: Emotion Analysis
            print("🎭 Step 2: Emotion analysis...")
            text_emotion = self.emotion_agent.analyze_text_emotion(original_text)
            audio_emotion = self.emotion_agent.analyze_audio_emotion(audio_data)
            
            # Combine emotion analyses
            combined_emotion = self._combine_emotion_analyses(text_emotion, audio_emotion)
            
            print(f"😊 Detected emotion: {combined_emotion['primary_emotion']} "
                  f"(confidence: {combined_emotion['confidence']:.2f})")
            
            # Step 3: Translation
            print("🌍 Step 3: Translation...")
            source_lang = self.current_user_profile['source_language']
            target_lang = self.current_user_profile['target_language']
            
            if source_lang == target_lang:
                # Same language, just pass through with emotion
                translation_result = {
                    'translated_text': original_text,
                    'confidence': 1.0,
                    'source_language': source_lang,
                    'target_language': target_lang
                }
            else:
                translation_result = self.translation_agent.translate_with_emotion(
                    text=original_text,
                    source_lang=source_lang,
                    target_lang=target_lang,
                    emotion_context=combined_emotion
                )
            
            translated_text = translation_result['translated_text']
            print(f"🔄 Translated: '{translated_text}'")
            
            # Step 4: Voice Synthesis
            print("🔊 Step 4: Voice synthesis...")
            original_voice_chars = speech_result.get('speaker_characteristics')
            
            synthesized_audio = self.voice_agent.synthesize_emotional_voice(
                text=translated_text,
                emotion_data=combined_emotion,
                original_voice_characteristics=original_voice_chars
            )
            
            # Step 5: Audio Output
            print("📢 Step 5: Audio output...")
            self.audio_manager.play_audio_data(synthesized_audio)
            
            # Update session statistics
            processing_time = time.time() - start_time
            self._update_session_stats(processing_time, combined_emotion['confidence'])
            
            print(f"⚡ Processing completed in {processing_time:.2f}s")
            self._print_translation_summary(
                original_text, translated_text, combined_emotion, processing_time
            )
            
        except Exception as e:
            print(f"❌ Processing pipeline error: {e}")
            import traceback
            traceback.print_exc()
    
    def _combine_emotion_analyses(self, text_emotion: Dict, audio_emotion: Dict) -> Dict[str, Any]:
        """Combine text and audio emotion analyses"""
        
        # Use text emotion as primary, audio as secondary
        text_confidence = text_emotion.get('confidence', 0.0)
        audio_confidence = audio_emotion.get('confidence', 0.0)
        
        if text_confidence >= audio_confidence:
            primary_emotion = text_emotion
            secondary_emotion = audio_emotion
        else:
            primary_emotion = audio_emotion
            secondary_emotion = text_emotion
        
        # Combine characteristics
        combined = primary_emotion.copy()
        
        # Add audio characteristics if available
        if 'audio_features' in audio_emotion:
            combined['audio_features'] = audio_emotion['audio_features']
        
        if 'voice_characteristics' in audio_emotion:
            combined['voice_characteristics'] = audio_emotion['voice_characteristics']
        
        # Average confidence if both are available
        if text_confidence > 0 and audio_confidence > 0:
            combined['confidence'] = (text_confidence + audio_confidence) / 2
        
        return combined
    
    def _update_session_stats(self, processing_time: float, emotion_confidence: float):
        """Update session statistics"""
        self.session_stats['translations_count'] += 1
        
        # Update average latency
        current_avg = self.session_stats['average_latency']
        count = self.session_stats['translations_count']
        self.session_stats['average_latency'] = ((current_avg * (count - 1)) + processing_time) / count
        
        # Update emotion accuracy (simplified)
        current_emotion_avg = self.session_stats['emotion_accuracy']
        self.session_stats['emotion_accuracy'] = ((current_emotion_avg * (count - 1)) + emotion_confidence) / count
    
    def _print_translation_summary(self, original: str, translated: str, 
                                 emotion: Dict, processing_time: float):
        """Print translation summary"""
        print("\n" + "="*60)
        print("📊 TRANSLATION SUMMARY")
        print("-"*60)
        print(f"🗣️  Original ({self.current_user_profile['source_language']}): {original}")
        print(f"🌍 Translated ({self.current_user_profile['target_language']}): {translated}")
        print(f"🎭 Emotion: {emotion['primary_emotion']} (confidence: {emotion['confidence']:.2f})")
        print(f"💪 Assertiveness: {emotion.get('assertiveness_level', 0.5):.2f}")
        print(f"❤️  Empathy: {emotion.get('empathy_score', 0.5):.2f}")
        print(f"⚡ Processing Time: {processing_time:.2f}s")
        print("="*60 + "\n")
    
    def _print_system_status(self):
        """Print current system status"""
        print("\n" + "🎯 SYSTEM STATUS")
        print("-"*40)
        print(f"User Profile: {self.current_user_profile['name']}")
        print(f"Source Language: {self.current_user_profile['source_language']}")
        print(f"Target Language: {self.current_user_profile['target_language']}")
        print(f"Voice Cloning: {'✅' if self.current_user_profile['voice_cloning'] else '❌'}")
        print(f"Emotion Preservation: {'✅' if self.current_user_profile['emotion_preservation'] else '❌'}")
        print("-"*40)
    
    def start_real_time_translation(self):
        """Start real-time translation system"""
        if self.is_running:
            print("⚠️ System already running")
            return
        
        self.is_running = True
        self.session_stats['session_start'] = time.time()
        
        print("🚀 Starting Real-Time Universal Emotional Translation")
        print("👄 Start speaking... (Press Ctrl+C to stop)")
        
        # Start audio capture
        self.audio_manager.start_continuous_recording()
        
        try:
            while self.is_running:
                time.sleep(0.1)
                
                # Show live audio levels
                levels = self.audio_manager.get_audio_levels()
                if levels['volume'] > 0:
                    volume_bar = "█" * int(levels['volume'] * 20)
                    print(f"\r🎚️  Volume: [{volume_bar:<20}] {levels['volume']:.2f}", end="", flush=True)
                
        except KeyboardInterrupt:
            print("\n🛑 Stopping translation system...")
            self.stop_translation()
    
    def stop_translation(self):
        """Stop real-time translation"""
        self.is_running = False
        self.audio_manager.stop_recording()
        
        # Print session summary
        if self.session_stats['session_start']:
            session_duration = time.time() - self.session_stats['session_start']
            print(f"\n📊 SESSION SUMMARY")
            print(f"Duration: {session_duration:.1f}s")
            print(f"Translations: {self.session_stats['translations_count']}")
            print(f"Average Latency: {self.session_stats['average_latency']:.2f}s")
            print(f"Emotion Accuracy: {self.session_stats['emotion_accuracy']:.2f}")
        
        print("✅ Translation system stopped")
    
    def cleanup(self):
        """Clean up all resources"""
        self.stop_translation()
        self.audio_manager.cleanup()
        print("🧹 System cleanup completed")

def main():
    """Main entry point"""
    config_path = "/home/ubuntu/UE_Model_A_Offline/src/config.json"
    
    try:
        # Initialize system
        ue_controller = UEMainController(config_path)
        
        # Start real-time translation
        ue_controller.start_real_time_translation()
        
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"❌ System error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if 'ue_controller' in locals():
            ue_controller.cleanup()

if __name__ == "__main__":
    main()
