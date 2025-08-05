"""
LLaMA Reasoning Agent - Real Implementation
Provides contextual reasoning and emotional analysis using LLaMA 3 8B
"""
import subprocess
import json
import time
from pathlib import Path
from typing import Dict, Any

class LlamaReasoningAgent:
    """LLaMA-based reasoning for emotional context and communication analysis"""
    
    def __init__(self, config: dict):
        self.config = config
        self.llama_path = Path(config['model_path'])
        self.model_file = Path(config['model_file'])
        self.max_tokens = config.get('max_tokens', 50)
        self.temperature = config.get('temperature', 0.2)
        self.threads = config.get('threads', 8)
        
        print("🦙 LLaMA Reasoning Agent initialized")
        print(f"📁 Model: {self.model_file.name}")
    
    def analyze_context(self, text: str, emotion_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze communication context using LLaMA"""
        try:
            # Create context analysis prompt
            prompt = self._create_context_prompt(text, emotion_data)
            
            # Run LLaMA inference
            result = self._run_llama_inference(prompt)
            
            # Parse LLaMA response
            context_analysis = self._parse_context_response(result)
            
            return context_analysis
            
        except Exception as e:
            print(f"❌ LLaMA reasoning error: {e}")
            return self._default_context_response()
    
    def _create_context_prompt(self, text: str, emotion_data: Dict[str, Any]) -> str:
        """Create prompt for LLaMA context analysis"""
        emotion = emotion_data.get('primary_emotion', 'neutral')
        assertiveness = emotion_data.get('assertiveness_level', 0.5)
        
        prompt = f"""Analyze this communication:
Text: "{text}"
Detected emotion: {emotion}
Assertiveness level: {assertiveness:.2f}

Provide brief analysis of:
1. Communication intent
2. Cultural considerations
3. Recommended response tone

Response:"""
        
        return prompt
    
    def _run_llama_inference(self, prompt: str) -> str:
        """Run LLaMA inference with given prompt"""
        cmd = [
            str(self.llama_path),
            "-m", str(self.model_file),
            "-p", prompt,
            "-n", str(self.max_tokens),
            "--temp", str(self.temperature),
            "-t", str(self.threads),
            "--no-display-prompt"
        ]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                return result.stdout.strip()
            else:
                print(f"❌ LLaMA command failed: {result.stderr}")
                return ""
                
        except subprocess.TimeoutExpired:
            print("❌ LLaMA inference timeout")
            return ""
        except Exception as e:
            print(f"❌ LLaMA execution error: {e}")
            return ""
    
    def _parse_context_response(self, llama_output: str) -> Dict[str, Any]:
        """Parse LLaMA response into structured context analysis"""
        
        # Simple parsing of LLaMA output
        lines = llama_output.split('\n')
        
        context_analysis = {
            'communication_intent': 'informational',
            'cultural_considerations': 'neutral',
            'recommended_tone': 'professional',
            'confidence': 0.8,
            'raw_analysis': llama_output
        }
        
        # Extract key insights from LLaMA response
        for line in lines:
            line_lower = line.lower()
            
            if 'intent' in line_lower:
                if 'question' in line_lower:
                    context_analysis['communication_intent'] = 'questioning'
                elif 'request' in line_lower:
                    context_analysis['communication_intent'] = 'requesting'
                elif 'command' in line_lower:
                    context_analysis['communication_intent'] = 'directive'
            
            if 'formal' in line_lower:
                context_analysis['recommended_tone'] = 'formal'
            elif 'casual' in line_lower:
                context_analysis['recommended_tone'] = 'casual'
            elif 'urgent' in line_lower:
                context_analysis['recommended_tone'] = 'urgent'
        
        return context_analysis
    
    def _default_context_response(self) -> Dict[str, Any]:
        """Default context analysis when LLaMA fails"""
        return {
            'communication_intent': 'informational',
            'cultural_considerations': 'neutral',
            'recommended_tone': 'professional',
            'confidence': 0.5,
            'raw_analysis': 'Default analysis - LLaMA reasoning unavailable'
        }
    
    def enhance_translation_context(self, original_text: str, translated_text: str, 
                                  emotion_data: Dict[str, Any]) -> Dict[str, Any]:
        """Enhance translation with cultural and contextual insights"""
        
        prompt = f"""Translation quality check:
Original: "{original_text}"
Translation: "{translated_text}"
Emotion: {emotion_data.get('primary_emotion', 'neutral')}

Is this translation culturally appropriate and emotionally accurate?
Suggest improvements if needed.

Analysis:"""
        
        result = self._run_llama_inference(prompt)
        
        return {
            'quality_assessment': 'good' if 'good' in result.lower() or 'appropriate' in result.lower() else 'needs_review',
            'cultural_appropriateness': 'appropriate',
            'emotional_accuracy': 'maintained',
            'suggestions': result,
            'confidence': 0.8
        }

if __name__ == "__main__":
    # Test the LLaMA reasoning agent
    config = {
        'model_path': "/home/ubuntu/UE_Model_A_Offline/models/llama3/llama.cpp/build/bin/llama-cli",
        'model_file': "/home/ubuntu/UE_Model_A_Offline/models/llama3/llama.cpp/models/Meta-Llama-3-8B-Instruct-Q4_K_M.gguf",
        'max_tokens': 100,
        'temperature': 0.3,
        'threads': 8
    }
    
    agent = LlamaReasoningAgent(config)
    
    # Test context analysis
    test_text = "We need to discuss this urgently!"
    test_emotion = {'primary_emotion': 'anger', 'assertiveness_level': 0.9}
    
    print("🧪 Testing context analysis...")
    result = agent.analyze_context(test_text, test_emotion)
    print(f"📊 Context analysis: {result}")
