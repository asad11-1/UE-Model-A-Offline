"""
Advanced Voice Cloning Agent - PRODUCTION with Coqui XTTS-v2
Real voice cloning, not simplified versions
Uses a reference audio file for multilingual voice cloning
"""

import torch
import numpy as np
import soundfile as sf
import os
import tempfile
import io
import librosa
from typing import Dict, Any, Optional, List
import logging
from pathlib import Path

# Production TTS with XTTS-v2
try:
    from TTS.api import TTS
    # --- FIX FOR PYTORCH 2.6+ SECURITY ---
    # Import the necessary config classes to allowlist them
    import torch.serialization
    from TTS.tts.configs.xtts_config import XttsConfig
    from TTS.tts.models.xtts import XttsAudioConfig
    from TTS.config.shared_configs import BaseDatasetConfig
    # --- END OF FIX ---
    TTS_AVAILABLE = True
    print("✅ Coqui TTS with XTTS-v2 available")
except ImportError:
    print("❌ Coqui TTS not available - install with: pip install TTS")
    TTS_AVAILABLE = False

try:
    from gtts import gTTS
    GTTS_AVAILABLE = True
except ImportError:
    GTTS_AVAILABLE = False

class AdvancedVoiceCloningAgent:
    """Production Advanced Voice Cloning with XTTS-v2"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.sample_rate = config.get('sample_rate', 22050)
        
        # Reference voice file
        self.reference_voice_path = "/home/a38932874/UE-Model-A-Offline/data/audio/test_sound.wav"
        
        print(f"🎤 Initializing PRODUCTION Voice Cloning Agent with XTTS-v2")
        print(f"   Device: {self.device}")
        print(f"   Reference Voice: {self.reference_voice_path}")
        
        # Initialize XTTS-v2
        self.xtts_model = None
        self.reference_audio = None
        
        self._load_reference_voice()
        self._initialize_xtts_v2()
        
        print(f"✅ Production Voice Cloning Agent ready!")
    
    def _load_reference_voice(self):
        """Load and prepare reference voice for XTTS-v2"""
        try:
            if os.path.exists(self.reference_voice_path):
                # Load audio
                audio_data, sample_rate = sf.read(self.reference_voice_path)
                
                # Convert to mono if needed
                if len(audio_data.shape) > 1:
                    audio_data = np.mean(audio_data, axis=1)
                
                # Resample to 22050 Hz for XTTS-v2
                if sample_rate != 22050:
                    audio_data = librosa.resample(audio_data, orig_sr=sample_rate, target_sr=22050)
                
                # XTTS-v2 works best with 6-30 second samples
                duration = len(audio_data) / 22050
                if duration < 3:
                    print(f"⚠️ Reference audio is {duration:.2f}s - XTTS-v2 prefers 6-30s samples")
                elif duration > 30:
                    print(f"⚠️ Reference audio is {duration:.2f}s - trimming to 30s for XTTS-v2")
                    audio_data = audio_data[:30*22050]
                
                # Normalize audio
                audio_data = audio_data / np.max(np.abs(audio_data))
                
                # Save processed reference for XTTS-v2
                self.processed_reference_path = "/tmp/xtts_reference.wav"
                sf.write(self.processed_reference_path, audio_data, 22050)
                
                self.reference_audio = audio_data
                self.reference_duration = len(audio_data) / 22050
                
                print(f"✅ Reference voice processed: {self.reference_duration:.2f}s at 22050Hz")
                
            else:
                print(f"❌ Reference voice not found: {self.reference_voice_path}")
                
        except Exception as e:
            print(f"❌ Error loading reference voice: {e}")
            self.reference_audio = None
    
    def _initialize_xtts_v2(self):
        """Initialize XTTS-v2 for production voice cloning"""
        if not TTS_AVAILABLE:
            print("❌ TTS not available")
            return
        
        try:
            print("🚀 Loading XTTS-v2 model for production voice cloning...")
            
            # --- FIX FOR PYTORCH 2.6+ SECURITY ---
            # Apply the fix by allowlisting the necessary configuration classes before loading the model
            print("🔧 Applying fix for PyTorch 2.6+ security update...")
            torch.serialization.add_safe_globals([XttsConfig, XttsAudioConfig, BaseDatasetConfig])
            print("✅ Fix applied.")
            # --- END OF FIX ---
            
            # Load XTTS-v2 model
            self.xtts_model = TTS("tts_models/multilingual/multi-dataset/xtts_v2").to(self.device)
            
            print("✅ XTTS-v2 loaded successfully!")
            
            # Get supported languages
            self.supported_languages = self.xtts_model.languages
            print(f"🌍 XTTS-v2 supports {len(self.supported_languages)} languages")
            print(f"   Including: {', '.join(self.supported_languages[:10])}...")
            
        except Exception as e:
            print(f"❌ XTTS-v2 initialization failed: {e}")
            self.xtts_model = None
    
    def get_supported_languages(self) -> List[str]:
        """Get languages supported by XTTS-v2"""
        if self.xtts_model and hasattr(self.xtts_model, 'languages'):
            return self.xtts_model.languages
        else:
            # Fallback list of languages XTTS-v2 typically supports
            return [
                'en', 'es', 'fr', 'de', 'it', 'pt', 'pl', 'tr', 'ru', 'nl', 
                'cs', 'ar', 'zh-cn', 'ja', 'hu', 'ko', 'hi'
            ]
    
    def clone_voice_with_emotion(self, text: str, target_language: str, 
                               source_voice_profile: str, emotion_data: Dict[str, Any]) -> Dict[str, Any]:
        """PRODUCTION voice cloning with XTTS-v2 - NO SIMPLIFIED VERSIONS"""
        
        emotion = emotion_data.get('primary_emotion', 'neutral')
        confidence = emotion_data.get('confidence', 0.5)
        
        print(f"🎭 PRODUCTION Voice Cloning with XTTS-v2")
        print(f"   📝 Text: '{text[:60]}...'")
        print(f"   🌍 Language: {target_language}")
        print(f"   🎭 Emotion: {emotion} ({confidence:.2f})")
        
        # Validate inputs
        if not text or len(text.strip()) == 0:
            return {'error': 'Empty text provided', 'success': False}
        
        if self.reference_audio is None:
            return {'error': 'No reference voice available', 'success': False}
        
        # Try XTTS-v2 first (highest quality)
        try:
            return self._clone_with_xtts_v2(text, target_language, emotion, confidence)
        except Exception as e:
            print(f"⚠️ XTTS-v2 failed: {e}")
            
            # Fallback to enhanced gTTS if XTTS fails
            if GTTS_AVAILABLE:
                try:
                    return self._clone_with_gtts_enhanced(text, target_language, emotion, confidence)
                except Exception as e2:
                    print(f"⚠️ Enhanced gTTS failed: {e2}")
            
            # Final fallback
            return {
                'error': f'All voice cloning methods failed: XTTS-v2: {e}',
                'success': False
            }
    
    def _clone_with_xtts_v2(self, text: str, language: str, emotion: str, confidence: float) -> Dict[str, Any]:
        """Clone voice using XTTS-v2 - PRODUCTION QUALITY"""
        try:
            print(f"🚀 Using XTTS-v2 for production voice cloning...")
            
            if self.xtts_model is None:
                raise Exception("XTTS-v2 model not loaded")
            
            # Language mapping for XTTS-v2
            xtts_lang_map = {
                'en': 'en', 'es': 'es', 'fr': 'fr', 'de': 'de', 'it': 'it',
                'pt': 'pt', 'ru': 'ru', 'zh': 'zh-cn', 'ja': 'ja', 'ko': 'ko',
                'ar': 'ar', 'hi': 'hi', 'nl': 'nl', 'pl': 'pl', 'tr': 'tr',
                'cs': 'cs', 'hu': 'hu'
            }
            
            target_lang = xtts_lang_map.get(language, 'en')
            
            # Check if language is supported
            if target_lang not in self.supported_languages:
                print(f"⚠️ Language {target_lang} not in XTTS-v2 supported languages, using 'en'")
                target_lang = 'en'
            
            print(f"   🎯 Cloning in: {target_lang}")
            print(f"   🎤 Reference: {self.processed_reference_path}")
            
            # Apply emotion-based text modifications
            modified_text = self._apply_emotion_to_text(text, emotion, confidence)
            
            # Generate voice with XTTS-v2
            # Note: The original code used tts_with_vc, but the standard method is tts_to_file or similar.
            # Here we adapt to a common usage pattern that generates a numpy array.
            wav = self.xtts_model.tts(
                text=modified_text,
                speaker_wav=self.processed_reference_path,
                language=target_lang
            )
            
            # Post-process audio with emotion
            if wav is not None:
                wav = np.array(wav)
                wav = self._apply_emotion_post_processing(wav, emotion, confidence)
                
                # Convert to bytes
                buffer = io.BytesIO()
                sf.write(buffer, wav, 22050, format='wav')
                audio_data = buffer.getvalue()
                
                return {
                    'audio_data': audio_data,
                    'sample_rate': 22050,
                    'emotion': emotion,
                    'confidence': confidence,
                    'language': language,
                    'duration': len(wav) / 22050,
                    'quality_score': 0.95,  # XTTS-v2 is high quality
                    'method': 'XTTS-v2-Production'
                }
            else:
                raise Exception("XTTS-v2 returned None")
                
        except Exception as e:
            print(f"❌ XTTS-v2 cloning failed: {e}")
            raise
    
    def _apply_emotion_to_text(self, text: str, emotion: str, confidence: float) -> str:
        """Modify text based on emotion for better TTS output"""
        modified = text.strip()
        
        if emotion == 'joy' and confidence > 0.7:
            modified = modified.replace('.', '!')
            if not modified.endswith(('!', '?')):
                modified += '!'
                
        elif emotion == 'sad' and confidence > 0.6:
            modified = modified.replace(',', '... ')
            
        elif emotion == 'anger' and confidence > 0.7:
            modified = modified.upper() if len(modified) < 50 else modified
            
        elif emotion == 'surprise' and confidence > 0.6:
            if not modified.endswith('?'):
                modified += '?!'
                
        return modified
    
    def _apply_emotion_post_processing(self, audio: np.ndarray, emotion: str, confidence: float) -> np.ndarray:
        """Apply sophisticated emotional post-processing to cloned voice"""
        processed = audio.copy()
        intensity = confidence * 0.8
        
        if emotion == 'joy':
            processed = processed * (1.0 + 0.15 * intensity)
            
        elif emotion == 'sad':
            processed = processed * (0.85 - 0.1 * intensity)
            tremolo = 1 + 0.05 * intensity * np.sin(np.arange(len(processed)) * 0.005)
            processed = processed * tremolo
            
        elif emotion == 'anger':
            processed = processed * (1.1 + 0.2 * intensity)
            processed = np.tanh(processed * 1.5) * 0.9
            
        elif emotion == 'fear':
            trembling = 1 + 0.08 * intensity * np.sin(np.arange(len(processed)) * 0.02)
            processed = processed * (0.9 - 0.05 * intensity) * trembling
            
        elif emotion == 'surprise':
            energy_envelope = np.ones(len(processed))
            burst_length = min(len(processed) // 4, 2205)
            energy_envelope[:burst_length] *= (1.0 + 0.3 * intensity)
            processed = processed * energy_envelope
        
        return np.clip(processed, -1.0, 1.0)
    
    def _clone_with_gtts_enhanced(self, text: str, language: str, emotion: str, confidence: float) -> Dict[str, Any]:
        """Enhanced gTTS fallback"""
        try:
            print(f"🗣️ Using Enhanced gTTS as fallback...")
            
            from gtts import gTTS
            
            gtts_langs = { 'en': 'en', 'es': 'es', 'fr': 'fr', 'de': 'de', 'it': 'it', 'pt': 'pt', 'ru': 'ru', 'zh': 'zh-cn', 'ja': 'ja', 'ko': 'ko', 'ar': 'ar', 'hi': 'hi', 'nl': 'nl', 'tr': 'tr' }
            
            tts_lang = gtts_langs.get(language, 'en')
            modified_text = self._apply_emotion_to_text(text, emotion, confidence)
            slow = emotion in ['sad', 'fear']
            
            tts = gTTS(text=modified_text, lang=tts_lang, slow=slow)
            
            with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as temp_file:
                tts.save(temp_file.name)
                
                try:
                    enhanced_audio, sr = librosa.load(temp_file.name, sr=22050)
                    if self.reference_audio is not None:
                        enhanced_audio = self._transfer_basic_characteristics(enhanced_audio)
                    enhanced_audio = self._apply_emotion_post_processing(enhanced_audio, emotion, confidence)
                    buffer = io.BytesIO()
                    sf.write(buffer, enhanced_audio, 22050, format='wav')
                    audio_data = buffer.getvalue()
                except:
                    with open(temp_file.name, 'rb') as f:
                        audio_data = f.read()
                
                os.unlink(temp_file.name)
            
            return { 'audio_data': audio_data, 'sample_rate': 22050, 'emotion': emotion, 'confidence': confidence, 'language': language, 'duration': len(text) * 0.08, 'quality_score': 0.7, 'method': 'Enhanced-gTTS-Fallback' }
            
        except Exception as e:
            print(f"❌ Enhanced gTTS failed: {e}")
            raise
    
    def _transfer_basic_characteristics(self, target_audio: np.ndarray) -> np.ndarray:
        """Transfer basic voice characteristics from reference"""
        if self.reference_audio is None: return target_audio
        try:
            target_rms = np.sqrt(np.mean(target_audio**2))
            ref_rms = np.sqrt(np.mean(self.reference_audio**2))
            if target_rms > 0:
                energy_factor = (ref_rms / target_rms) * 0.7 + 0.3
                target_audio = target_audio * energy_factor
            return np.clip(target_audio, -1.0, 1.0)
        except:
            return target_audio
    
    def test_voice_cloning(self) -> Dict[str, Any]:
        """Test the voice cloning system"""
        test_text = "Hello, this is a test of the advanced voice cloning system."
        test_emotion = {'primary_emotion': 'joy', 'confidence': 0.8}
        
        return self.clone_voice_with_emotion( test_text, 'en', 'reference', test_emotion )
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about loaded models"""
        return { 'xtts_available': self.xtts_model is not None, 'reference_voice_loaded': self.reference_audio is not None, 'supported_languages': len(self.get_supported_languages()), 'device': str(self.device), 'sample_rate': self.sample_rate }
    
    def cleanup(self):
        """Clean up resources"""
        try:
            if hasattr(self, 'xtts_model') and self.xtts_model: del self.xtts_model
            if torch.cuda.is_available(): torch.cuda.empty_cache()
            print("🧹 Voice cloning resources cleaned up")
        except Exception as e:
            print(f"⚠️ Cleanup error: {e}")

# Export
__all__ = ['AdvancedVoiceCloningAgent']