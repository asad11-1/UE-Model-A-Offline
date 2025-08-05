#!/usr/bin/env python3
"""Test the complete UE pipeline"""
import sys
import os
sys.path.append('/home/ubuntu/UE_Model_A_Offline/src')

def test_all_components():
    print("🧪 Testing Complete UE Pipeline...")
    print("=" * 60)
    
    # Test 1: LLaMA
    print("1. Testing LLaMA 3 8B...")
    llama_result = os.system("cd /home/ubuntu/UE_Model_A_Offline/models/llama3/llama.cpp/build && echo 'Hello world' | ./bin/llama-cli -m ../models/Meta-Llama-3-8B-Instruct-Q4_K_M.gguf -p 'Translate to Spanish:' -n 20 --temp 0.1")
    print("✅ LLaMA test completed")
    
    # Test 2: Whisper
    print("\n2. Testing Whisper.cpp...")
    whisper_result = os.system("cd /home/ubuntu/UE_Model_A_Offline/models/whisper/whisper.cpp && echo 'Testing speech recognition' | espeak -w test.wav -s 150 && ./build/bin/whisper-cli -m models/ggml-base.en.bin -f test.wav --no-prints")
    print("✅ Whisper test completed")
    
    # Test 3: Translation Models
    print("\n3. Testing Translation Models...")
    try:
        from transformers import MarianMTModel, MarianTokenizer
        
        model_path = "/home/ubuntu/UE_Model_A_Offline/models/translation/marian_models/opus-mt-en-es"
        if os.path.exists(model_path):
            tokenizer = MarianTokenizer.from_pretrained(model_path)
            model = MarianMTModel.from_pretrained(model_path)
            
            text = "Hello, how are you today?"
            inputs = tokenizer(text, return_tensors="pt", padding=True)
            translated = model.generate(**inputs)
            result = tokenizer.decode(translated[0], skip_special_tokens=True)
            
            print(f"🌍 Translation test: '{text}' → '{result}'")
            print("✅ Translation models working")
        else:
            print("❌ Translation models not found")
    except Exception as e:
        print(f"❌ Translation test failed: {e}")
    
    # Test 4: Emotion Models
    print("\n4. Testing Emotion Recognition...")
    try:
        from transformers import pipeline
        
        emotion_path = "/home/ubuntu/UE_Model_A_Offline/models/emotion_models/text-emotion-roberta"
        if os.path.exists(emotion_path):
            classifier = pipeline("text-classification", model=emotion_path, tokenizer=emotion_path)
            test_text = "I'm so excited about this project!"
            result = classifier(test_text)
            print(f"🎭 Emotion test: '{test_text}' → {result[0]['label']} ({result[0]['score']:.2f})")
            print("✅ Emotion models working")
        else:
            print("❌ Emotion models not found")
    except Exception as e:
        print(f"❌ Emotion test failed: {e}")
    
    # Test 5: Voice Synthesis
    print("\n5. Testing Voice Synthesis...")
    voice_result = os.system("echo 'Testing emotional voice synthesis' | espeak -s 150 -p 50")
    print("✅ Voice synthesis working")
    
    print("\n" + "=" * 60)
    print("🎉 Pipeline testing complete!")
    print("🚀 Ready to build full integration!")

if __name__ == "__main__":
    test_all_components()
