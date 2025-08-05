"""
Speech Recognition Agent using Whisper.cpp
Real implementation for Model A Offline
"""
import subprocess
import tempfile
import json
import time
import pyaudio
import wave
import numpy as np
from pathlib import Path

class SpeechRecognitionAgent:
    """Real-time speech recognition using Whisper.cpp"""
    
    def __init__(self, config: dict):
        self.whisper_path = Path("/home/ubuntu/UE_Model_A_Offline/models/whisper/whisper.cpp/build/bin/whisper-cli")
        self.model_path = Path("/home/ubuntu/UE_Model_A_Offline/models/whisper/whisper.cpp/models/ggml-base.en.bin")
        self.config = config
        
        # Audio settings
        self.sample_rate = 16000
        self.chunk_size = 1024
        self.channels = 1
        
        # Initialize PyAudio
        self.audio = pyaudio.PyAudio()
        self.stream = None
        
        print("🎤 Speech Recognition Agent initialized")
    
    def start_audio_stream(self):
        """Start microphone input stream"""
        try:
            self.stream = self.audio.open(
                format=pyaudio.paInt16,
                channels=self.channels,
                rate=self.sample_rate,
                input=True,
                frames_per_buffer=self.chunk_size
            )
            print("🔴 Audio stream started")
        except Exception as e:
            print(f"⚠️ Audio stream not available: {e}")
    
    def capture_audio_chunk(self, duration: float = 3.0) -> bytes:
        """Capture audio chunk from microphone"""
        if not self.stream:
            self.start_audio_stream()
        
        if not self.stream:
            # Fallback: generate silence if no audio device
            print("🔇 No audio device, generating silence")
            silence_samples = int(self.sample_rate * duration)
            silence = np.zeros(silence_samples, dtype=np.int16)
            return silence.tobytes()
        
        frames = []
        for _ in range(int(self.sample_rate / self.chunk_size * duration)):
            try:
                data = self.stream.read(self.chunk_size, exception_on_overflow=False)
                frames.append(data)
            except Exception as e:
                print(f"⚠️ Audio read error: {e}")
                break
        
        return b''.join(frames)
    
    def transcribe(self, audio_data: bytes) -> dict:
        """Transcribe audio using Whisper.cpp"""
        start_time = time.time()
        
        # Save audio to temporary file
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
            # Convert bytes to WAV format
            wf = wave.open(temp_file.name, 'wb')
            wf.setnchannels(self.channels)
            wf.setsampwidth(self.audio.get_sample_size(pyaudio.paInt16))
            wf.setframerate(self.sample_rate)
            wf.writeframes(audio_data)
            wf.close()
            
            # Run Whisper.cpp
            cmd = [
                str(self.whisper_path),
                "-m", str(self.model_path),
                "-f", temp_file.name,
                "--no-prints"
            ]
            
            try:
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
                
                if result.returncode == 0:
                    # Parse Whisper output
                    transcript_text = self._parse_whisper_output(result.stdout)
                    
                    return {
                        'text': transcript_text,
                        'confidence': 0.95,  # Whisper doesn't provide confidence, use default
                        'language': 'en',
                        'start_time': start_time,
                        'processing_time': time.time() - start_time,
                        'speaker_characteristics': self._extract_voice_characteristics(audio_data)
                    }
                else:
                    print(f"❌ Whisper failed: {result.stderr}")
                    return self._default_transcription_response(start_time)
                    
            except subprocess.TimeoutExpired:
                print("❌ Whisper transcription timeout")
                return self._default_transcription_response(start_time)
            except Exception as e:
                print(f"❌ Whisper error: {e}")
                return self._default_transcription_response(start_time)
            finally:
                # Clean up temp file
                Path(temp_file.name).unlink(missing_ok=True)
    
    def _parse_whisper_output(self, output: str) -> str:
        """Parse Whisper CLI output to extract text"""
        lines = output.strip().split('\n')
        for line in lines:
            # Skip timestamp lines
            if '-->' in line or line.strip().startswith('['):
                continue
            # Get actual transcription text
            if line.strip():
                # Remove any remaining timestamp markers
                clean_line = line.strip()
                if ']' in clean_line:
                    clean_line = clean_line.split(']', 1)[-1].strip()
                return clean_line
        return ""
    
    def _extract_voice_characteristics(self, audio_data: bytes) -> dict:
        """Extract voice characteristics for cloning"""
        try:
            # Convert audio data to numpy array
            audio_array = np.frombuffer(audio_data, dtype=np.int16)
            
            # Basic voice characteristics
            return {
                'pitch_mean': float(np.mean(audio_array)),
                'pitch_std': float(np.std(audio_array)),
                'volume': float(np.max(np.abs(audio_array))),
                'speaking_rate': len(audio_array) / self.sample_rate
            }
        except Exception as e:
            print(f"⚠️ Voice characteristics extraction error: {e}")
            return {
                'pitch_mean': 0.0,
                'pitch_std': 0.0,
                'volume': 0.0,
                'speaking_rate': 1.0
            }
    
    def _default_transcription_response(self, start_time: float) -> dict:
        """Default response when transcription fails"""
        return {
            'text': "",
            'confidence': 0.0,
            'language': 'en',
            'start_time': start_time,
            'processing_time': time.time() - start_time,
            'speaker_characteristics': {
                'pitch_mean': 0.0,
                'pitch_std': 0.0,
                'volume': 0.0,
                'speaking_rate': 1.0
            }
        }
    
    def stop_audio_stream(self):
        """Stop audio stream"""
        if self.stream:
            try:
                self.stream.stop_stream()
                self.stream.close()
            except Exception as e:
                print(f"⚠️ Error stopping audio stream: {e}")
            finally:
                self.stream = None
        
        try:
            self.audio.terminate()
        except Exception as e:
            print(f"⚠️ Error terminating audio: {e}")
        
        print("⏹️ Audio stream stopped")

if __name__ == "__main__":
    # Test the speech recognition agent
    config = {"model": "base.en"}
    agent = SpeechRecognitionAgent(config)
    
    print("🎤 Testing audio capture...")
    try:
        audio_data = agent.capture_audio_chunk(2.0)
        result = agent.transcribe(audio_data)
        print(f"📝 Transcription result: {result}")
    except Exception as e:
        print(f"❌ Test failed: {e}")
    finally:
        agent.stop_audio_stream()
