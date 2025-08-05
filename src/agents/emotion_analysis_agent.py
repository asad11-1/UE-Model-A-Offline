"""
Emotion Analysis Agent - Real Implementation
Analyzes text and audio for emotional context
"""
import torch
import librosa
import numpy as np
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from transformers import Wav2Vec2Processor, Wav2Vec2ForSequenceClassification
import tempfile
import wave
from typing import Dict, Any

class EmotionAnalysisAgent:
    """Real emotion analysis using transformer models"""
    
    def __init__(self, config: dict):
        self.config = config
        
        # Load text emotion model
        print("🎭 Loading text emotion model...")
        self.text_tokenizer = AutoTokenizer.from_pretrained(config['text_model_path'], local_files_only=True)
        self.text_model = AutoModelForSequenceClassification.from_pretrained(config['text_model_path'], local_files_only=True)
        
        # Load speech emotion model
        print("🎤 Loading speech emotion model...")
        self.speech_processor = Wav2Vec2Processor.from_pretrained(config['speech_model_path'], local_files_only=True)
        self.speech_model = Wav2Vec2ForSequenceClassification.from_pretrained(config['speech_model_path'], local_files_only=True)
        
        # Emotion mapping
        self.emotion_labels = ['anger', 'disgust', 'fear', 'joy', 'neutral', 'sadness', 'surprise']
        
        print("✅ Emotion Analysis Agent initialized")
    
    def analyze_text_emotion(self, text: str) -> Dict[str, Any]:
        """Analyze emotion from text"""
        try:
            # Tokenize and predict
            inputs = self.text_tokenizer(text, return_tensors="pt", truncation=True, padding=True)
            
            with torch.no_grad():
                outputs = self.text_model(**inputs)
                predictions = torch.nn.functional.softmax(outputs.logits, dim=-1)
            
            # Get top emotion
            predicted_class = torch.argmax(predictions, dim=-1).item()
            confidence = predictions[0][predicted_class].item()
            emotion_label = self.emotion_labels[predicted_class] if predicted_class < len(self.emotion_labels) else 'neutral'
            
            return {
                'primary_emotion': emotion_label,
                'confidence': float(confidence),
                'all_emotions': {
                    label: float(predictions[0][i]) 
                    for i, label in enumerate(self.emotion_labels[:len(predictions[0])])
                },
                'assertiveness_level': self._calculate_assertiveness(text, emotion_label),
                'empathy_score': self._calculate_empathy(text),
                'analysis_type': 'text'
            }
            
        except Exception as e:
            print(f"❌ Text emotion analysis error: {e}")
            return self._default_emotion_response()
    
    def analyze_audio_emotion(self, audio_data: bytes) -> Dict[str, Any]:
        """Analyze emotion from audio data"""
        try:
            # Convert audio data to format for Wav2Vec2
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
                # Write audio data as WAV
                wf = wave.open(temp_file.name, 'wb')
                wf.setnchannels(1)
                wf.setsampwidth(2)  # 16-bit
                wf.setframerate(16000)
                wf.writeframes(audio_data)
                wf.close()
                
                # Load audio with librosa
                audio_array, sample_rate = librosa.load(temp_file.name, sr=16000)
                
                # Process with Wav2Vec2
                inputs = self.speech_processor(audio_array, sampling_rate=16000, return_tensors="pt", padding=True)
                
                with torch.no_grad():
                    outputs = self.speech_model(**inputs)
                    predictions = torch.nn.functional.softmax(outputs.logits, dim=-1)
                
                # Get emotion
                predicted_class = torch.argmax(predictions, dim=-1).item()
                confidence = predictions[0][predicted_class].item()
                
                # Audio-specific metrics
                audio_features = self._extract_audio_features(audio_array, sample_rate)
                
                return {
                    'primary_emotion': self.emotion_labels[predicted_class] if predicted_class < len(self.emotion_labels) else 'neutral',
                    'confidence': float(confidence),
                    'audio_features': audio_features,
                    'voice_characteristics': self._analyze_voice_characteristics(audio_array),
                    'analysis_type': 'audio'
                }
                
        except Exception as e:
            print(f"❌ Audio emotion analysis error: {e}")
            return self._default_emotion_response()
    
    def _calculate_assertiveness(self, text: str, emotion: str) -> float:
        """Calculate assertiveness level from text"""
        assertive_words = ['must', 'need', 'require', 'demand', 'insist', 'should', 'will', 'shall']
        question_words = ['could', 'would', 'might', 'perhaps', 'maybe', 'possibly']
        
        text_lower = text.lower()
        assertive_count = sum(1 for word in assertive_words if word in text_lower)
        question_count = sum(1 for word in question_words if word in text_lower)
        
        # Base assertiveness from emotion
        emotion_assertiveness = {
            'anger': 0.9, 'joy': 0.6, 'fear': 0.2, 
            'sadness': 0.3, 'neutral': 0.5, 'surprise': 0.4, 'disgust': 0.7
        }
        
        base_score = emotion_assertiveness.get(emotion, 0.5)
        
        # Adjust based on word analysis
        if assertive_count > question_count:
            return min(1.0, base_score + 0.2)
        elif question_count > assertive_count:
            return max(0.0, base_score - 0.2)
        
        return base_score
    
    def _calculate_empathy(self, text: str) -> float:
        """Calculate empathy score from text"""
        empathy_words = ['understand', 'feel', 'sorry', 'help', 'support', 'care', 'concern', 'sympathize']
        text_lower = text.lower()
        empathy_count = sum(1 for word in empathy_words if word in text_lower)
        
        # Normalize by text length
        text_length = len(text.split())
        return min(1.0, empathy_count / max(1, text_length) * 10)
    
    def _extract_audio_features(self, audio_array: np.ndarray, sample_rate: int) -> Dict[str, float]:
        """Extract audio features for emotion analysis"""
        return {
            'pitch_mean': float(np.mean(librosa.feature.spectral_centroid(y=audio_array, sr=sample_rate))),
            'pitch_std': float(np.std(librosa.feature.spectral_centroid(y=audio_array, sr=sample_rate))),
            'energy': float(np.mean(librosa.feature.rms(y=audio_array))),
            'tempo': float(librosa.beat.tempo(y=audio_array, sr=sample_rate)[0]),
            'zero_crossing_rate': float(np.mean(librosa.feature.zero_crossing_rate(audio_array)))
        }
    
    def _analyze_voice_characteristics(self, audio_array: np.ndarray) -> Dict[str, float]:
        """Analyze voice characteristics for cloning"""
        return {
            'fundamental_frequency': float(np.mean(audio_array)),
            'amplitude_variation': float(np.std(audio_array)),
            'speaking_rate': len(audio_array) / 16000,  # Assuming 16kHz sample rate
            'volume_level': float(np.max(np.abs(audio_array)))
        }
    
    def _default_emotion_response(self) -> Dict[str, Any]:
        """Default response when emotion analysis fails"""
        return {
            'primary_emotion': 'neutral',
            'confidence': 0.5,
            'assertiveness_level': 0.5,
            'empathy_score': 0.5,
            'analysis_type': 'default'
        }

if __name__ == "__main__":
    # Test the emotion analysis agent
    config = {
        'text_model_path': "/home/ubuntu/UE_Model_A_Offline/models/emotion_models/text-emotion-roberta",
        'speech_model_path': "/home/ubuntu/UE_Model_A_Offline/models/emotion_models/speech-emotion-wav2vec2"
    }
    
    agent = EmotionAnalysisAgent(config)
    
    # Test text analysis
    test_texts = [
        "I'm so excited about this project!",
        "I'm worried this might not work",
        "We need to get this done immediately!"
    ]
    
    for text in test_texts:
        result = agent.analyze_text_emotion(text)
        print(f"Text: '{text}'")
        print(f"Emotion: {result['primary_emotion']} (confidence: {result['confidence']:.2f})")
        print(f"Assertiveness: {result['assertiveness_level']:.2f}")
        print(f"Empathy: {result['empathy_score']:.2f}")
        print("-" * 50)
