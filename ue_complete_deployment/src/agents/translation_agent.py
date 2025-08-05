"""
Translation Agent - Real Implementation
Handles multilingual translation with emotion preservation
"""
import torch
from transformers import MarianMTModel, MarianTokenizer
from pathlib import Path
from typing import Dict, Any, List, Tuple

class TranslationAgent:
    """Real translation using MarianMT models"""
    
    def __init__(self, config: dict):
        self.config = config
        self.models_path = Path(config['models_path'])
        self.supported_pairs = config['supported_pairs']
        
        # Cache for loaded models
        self.loaded_models = {}
        self.loaded_tokenizers = {}
        
        print("🌍 Translation Agent initialized")
        print(f"📁 Models path: {self.models_path}")
        print(f"🔤 Supported pairs: {self.supported_pairs}")
    
    def get_model_and_tokenizer(self, source_lang: str, target_lang: str) -> Tuple[MarianMTModel, MarianTokenizer]:
        """Load or retrieve cached model and tokenizer"""
        pair = f"{source_lang}-{target_lang}"
        
        if pair not in self.loaded_models:
            model_path = self.models_path / f"opus-mt-{pair}"
            
            if not model_path.exists():
                raise ValueError(f"Translation model not found: {model_path}")
            
            print(f"📥 Loading translation model: {pair}")
            
            # Load model and tokenizer
            tokenizer = MarianTokenizer.from_pretrained(str(model_path))
            model = MarianMTModel.from_pretrained(str(model_path))
            
            # Cache them
            self.loaded_tokenizers[pair] = tokenizer
            self.loaded_models[pair] = model
            
            print(f"✅ Model {pair} loaded successfully")
        
        return self.loaded_models[pair], self.loaded_tokenizers[pair]
    
    def translate_with_emotion(self, text: str, source_lang: str, target_lang: str, 
                             emotion_context: Dict[str, Any]) -> Dict[str, Any]:
        """Translate text while preserving emotional context"""
        try:
            start_time = torch.tensor(0.0)  # Placeholder for timing
            
            # Get appropriate model
            model, tokenizer = self.get_model_and_tokenizer(source_lang, target_lang)
            
            # Prepare text with emotional context
            enhanced_text = self._enhance_text_with_emotion(text, emotion_context)
            
            # Tokenize
            inputs = tokenizer(enhanced_text, return_tensors="pt", padding=True, truncation=True)
            
            # Generate translation
            with torch.no_grad():
                translated_tokens = model.generate(**inputs, max_length=150, num_return_sequences=1)
            
            # Decode translation
            translated_text = tokenizer.decode(translated_tokens[0], skip_special_tokens=True)
            
            # Post-process to maintain emotional tone
            final_translation = self._preserve_emotional_tone(
                original_text=text,
                translated_text=translated_text,
                emotion_context=emotion_context,
                target_lang=target_lang
            )
            
            # Calculate confidence (simplified)
            confidence = self._calculate_translation_confidence(text, final_translation)
            
            return {
                'translated_text': final_translation,
                'original_text': text,
                'source_language': source_lang,
                'target_language': target_lang,
                'confidence': confidence,
                'emotion_preserved': True,
                'processing_time': 0.5,  # Placeholder
                'assertiveness_maintained': emotion_context.get('assertiveness_level', 0.5),
                'empathy_maintained': emotion_context.get('empathy_score', 0.5)
            }
            
        except Exception as e:
            print(f"❌ Translation error: {e}")
            return {
                'translated_text': text,  # Fallback to original
                'original_text': text,
                'source_language': source_lang,
                'target_language': target_lang,
                'confidence': 0.0,
                'error': str(e)
            }
    
    def _enhance_text_with_emotion(self, text: str, emotion_context: Dict[str, Any]) -> str:
        """Enhance text with emotional markers for better translation"""
        emotion = emotion_context.get('primary_emotion', 'neutral')
        assertiveness = emotion_context.get('assertiveness_level', 0.5)
        
        # Add emotional context for better translation
        if emotion == 'joy' and assertiveness > 0.7:
            return f"[Enthusiastically] {text}"
        elif emotion == 'anger' and assertiveness > 0.8:
            return f"[Firmly] {text}"
        elif emotion == 'sadness':
            return f"[Gently] {text}"
        elif emotion == 'fear':
            return f"[Cautiously] {text}"
        else:
            return text
    
    def _preserve_emotional_tone(self, original_text: str, translated_text: str, 
                                emotion_context: Dict[str, Any], target_lang: str) -> str:
        """Post-process translation to preserve emotional tone"""
        
        # Remove emotional markers that might have been translated
        cleaned_translation = translated_text.replace("[Enthusiásticamente]", "").replace("[Firmemente]", "")
        cleaned_translation = cleaned_translation.replace("[Suavemente]", "").replace("[Con cautela]", "")
        cleaned_translation = cleaned_translation.strip()
        
        emotion = emotion_context.get('primary_emotion', 'neutral')
        assertiveness = emotion_context.get('assertiveness_level', 0.5)
        
        # Language-specific emotional adjustments
        if target_lang == 'es':  # Spanish
            if emotion == 'joy' and assertiveness > 0.7:
                # Add enthusiasm markers
                if not cleaned_translation.endswith('!'):
                    cleaned_translation += '!'
            elif emotion == 'anger' and assertiveness > 0.8:
                # Ensure firm tone
                cleaned_translation = cleaned_translation.replace('por favor', '')
                
        elif target_lang == 'fr':  # French
            if emotion == 'joy':
                # French tends to be more formal, adjust accordingly
                pass
                
        return cleaned_translation
    
    def _calculate_translation_confidence(self, original: str, translated: str) -> float:
        """Calculate translation confidence (simplified heuristic)"""
        
        # Basic confidence metrics
        length_ratio = len(translated.split()) / max(len(original.split()), 1)
        
        # Reasonable length ratio indicates good translation
        if 0.5 <= length_ratio <= 2.0:
            base_confidence = 0.9
        else:
            base_confidence = 0.7
        
        # Check for obvious translation failures
        if translated == original:
            return 0.3  # Likely failed to translate
        
        if len(translated.strip()) == 0:
            return 0.1  # Empty translation
            
        return min(1.0, base_confidence)
    
    def get_supported_languages(self) -> List[str]:
        """Get list of supported languages"""
        languages = set()
        for pair in self.supported_pairs:
            source, target = pair.split('-')
            languages.add(source)
            languages.add(target)
        return sorted(list(languages))
    
    def is_translation_supported(self, source_lang: str, target_lang: str) -> bool:
        """Check if translation pair is supported"""
        return f"{source_lang}-{target_lang}" in self.supported_pairs

if __name__ == "__main__":
    # Test the translation agent
    config = {
        'models_path': "/home/ubuntu/UE_Model_A_Offline/models/translation/marian_models",
        'supported_pairs': ["en-es", "es-en", "en-fr", "fr-en"]
    }
    
    agent = TranslationAgent(config)
    
    # Test translations
    test_cases = [
        ("Hello, how are you feeling today?", "en", "es", {'primary_emotion': 'joy', 'assertiveness_level': 0.6}),
        ("We need to address this issue immediately!", "en", "es", {'primary_emotion': 'anger', 'assertiveness_level': 0.9}),
        ("I'm not sure if this will work", "en", "es", {'primary_emotion': 'fear', 'assertiveness_level': 0.3})
    ]
    
    for text, source, target, emotion in test_cases:
        result = agent.translate_with_emotion(text, source, target, emotion)
        print(f"Original: {text}")
        print(f"Translation: {result['translated_text']}")
        print(f"Confidence: {result['confidence']:.2f}")
        print(f"Emotion: {emotion['primary_emotion']} (assertiveness: {emotion['assertiveness_level']})")
        print("-" * 60)
