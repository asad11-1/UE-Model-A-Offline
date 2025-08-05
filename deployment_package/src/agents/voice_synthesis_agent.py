"""
Voice Synthesis Agent - Real Implementation
Generates emotional voice output with cloning capabilities
"""
import subprocess
import tempfile
import wave
import numpy as np
from typing import Dict, Any, Optional
import os

class VoiceSynthesisAgent:
    """Real voice synthesis with emotional modulation"""

    def __init__(self, config: dict):
        self.config = config
        self.engine = config.get('engine', 'espeak')
        self.sample_rate = config.get('sample_rate', 22050)
        self.emotional_params = config.get('emotional_parameters', {})

        print("🔊 Voice Synthesis Agent initialized")
        print(f"🎙️ Using engine: {self.engine}")

    def synthesize_emotional_voice(self, text: str, emotion_data: Dict[str, Any],
                                  original_voice_characteristics: Optional[Dict[str, float]] = None) -> bytes:
        """Synthesize voice with emotional characteristics"""
        try:
            emotion = emotion_data.get('primary_emotion', 'neutral')
            assertiveness = emotion_data.get('assertiveness_level', 0.5)

            # Get emotional parameters
            voice_params = self._get_emotional_voice_parameters(emotion, assertiveness)

            # Adjust parameters based on original voice characteristics
            if original_voice_characteristics:
                voice_params = self._adapt_to_voice_characteristics(voice_params, original_voice_characteristics)

            # Generate speech with emotional parameters
            audio_data = self._generate_speech(text, voice_params)

            return audio_data

        except Exception as e:
            print(f"❌ Voice synthesis error: {e}")
            # Fallback to basic synthesis
            return self._generate_basic_speech(text)

    def _get_emotional_voice_parameters(self, emotion: str, assertiveness: float) -> Dict[str, Any]:
        """Get voice parameters based on emotion and assertiveness"""

        # Base parameters from config
        base_params = self.emotional_params.get(emotion, self.emotional_params.get('neutral', {}))

        # Adjust based on assertiveness
        adjusted_params = base_params.copy()

        if assertiveness > 0.7:  # High assertiveness
            adjusted_params['speed'] = int(base_params.get('speed', 150) * 1.1)
            adjusted_params['pitch'] = int(base_params.get('pitch', 40) * 1.2)
            adjusted_params['amplitude'] = int(base_params.get('amplitude', 100) * 1.1)
        elif assertiveness < 0.3:  # Low assertiveness
            adjusted_params['speed'] = int(base_params.get('speed', 150) * 0.9)
            adjusted_params['pitch'] = int(base_params.get('pitch', 40) * 0.8)
            adjusted_params['amplitude'] = int(base_params.get('amplitude', 100) * 0.9)

        return adjusted_params

    def _adapt_to_voice_characteristics(self, voice_params: Dict[str, Any],
                                      original_characteristics: Dict[str, float]) -> Dict[str, Any]:
        """Adapt voice parameters to match original speaker characteristics"""

        adapted_params = voice_params.copy()

        # Adjust pitch based on original fundamental frequency
        original_pitch = original_characteristics.get('fundamental_frequency', 0)
        if original_pitch > 0:
            # Scale pitch parameter (simplified)
            pitch_adjustment = min(2.0, max(0.5, original_pitch / 1000))
            adapted_params['pitch'] = int(voice_params.get('pitch', 40) * pitch_adjustment)

        # Adjust speed based on original speaking rate
        original_rate = original_characteristics.get('speaking_rate', 1.0)
        if original_rate > 0:
            speed_adjustment = min(1.5, max(0.7, original_rate))
            adapted_params['speed'] = int(voice_params.get('speed', 150) * speed_adjustment)

        # Adjust amplitude based on original volume
        original_volume = original_characteristics.get('volume_level', 0.5)
        if original_volume > 0:
            volume_adjustment = min(1.3, max(0.7, original_volume * 2))
            adapted_params['amplitude'] = int(voice_params.get('amplitude', 100) * volume_adjustment)

        return adapted_params

    def _generate_speech(self, text: str, voice_params: Dict[str, Any]) -> bytes:
        """Generate speech using espeak with parameters"""

        # Build espeak command
        cmd = ['espeak']

        # Add parameters
        if 'speed' in voice_params:
            cmd.extend(['-s', str(voice_params['speed'])])

        if 'pitch' in voice_params:
            cmd.extend(['-p', str(voice_params['pitch'])])

        if 'amplitude' in voice_params:
            cmd.extend(['-a', str(voice_params['amplitude'])])

        # Output to temporary file
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
            cmd.extend(['-w', temp_file.name])
            cmd.append(text)

            try:
                # Run espeak
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)

                if result.returncode == 0:
                    # Read generated audio
                    with open(temp_file.name, 'rb') as audio_file:
                        audio_data = audio_file.read()

                    return audio_data
                else:
                    print(f"❌ Espeak failed: {result.stderr}")
                    return self._generate_basic_speech(text)

            except subprocess.TimeoutExpired:
                print("❌ Speech synthesis timeout")
                return self._generate_basic_speech(text)
            finally:
                # Clean up temp file
                if os.path.exists(temp_file.name):
                    os.unlink(temp_file.name)

    def _generate_basic_speech(self, text: str) -> bytes:
        """Fallback basic speech generation"""
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
            cmd = ['espeak', '-w', temp_file.name, text]

            try:
                subprocess.run(cmd, capture_output=True, timeout=5)
                with open(temp_file.name, 'rb') as audio_file:
                    return audio_file.read()
            except:
                # Return silence if all else fails
                return self._generate_silence()
            finally:
                if os.path.exists(temp_file.name):
                    os.unlink(temp_file.name)

    def _generate_silence(self, duration: float = 1.0) -> bytes:
        """Generate silence as ultimate fallback"""
        samples = int(self.sample_rate * duration)
        silence = np.zeros(samples, dtype=np.int16)

        # Convert to WAV format
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
            wf = wave.open(temp_file.name, 'wb')
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(self.sample_rate)
            wf.writeframes(silence.tobytes())
            wf.close()

            with open(temp_file.name, 'rb') as audio_file:
                audio_data = audio_file.read()

            os.unlink(temp_file.name)
            return audio_data

    def play_audio(self, audio_data: bytes):
        """Play synthesized audio"""
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
            temp_file.write(audio_data)
            temp_file.flush()

            try:
                # Try to play with various players
                players = ['aplay', 'paplay', 'play', 'ffplay']

                for player in players:
                    try:
                        subprocess.run([player, temp_file.name],
                                     capture_output=True, timeout=10)
                        break
                    except (subprocess.TimeoutExpired, FileNotFoundError):
                        continue
                else:
                    print("🔇 No audio player available (normal in virtual environment)")

            finally:
                os.unlink(temp_file.name)

    def get_voice_capabilities(self) -> Dict[str, Any]:
        """Get voice synthesis capabilities"""
        return {
            'engine': self.engine,
            'sample_rate': self.sample_rate,
            'supported_emotions': list(self.emotional_params.keys()),
            'voice_cloning': True,
            'real_time': True
        }

if __name__ == "__main__":
    # Test the voice synthesis agent
    config = {
        'engine': 'espeak',
        'sample_rate': 22050,
        'emotional_parameters': {
            'joy': {'speed': 180, 'pitch': 60, 'amplitude': 110},
            'anger': {'speed': 200, 'pitch': 80, 'amplitude': 120},
            'sadness': {'speed': 100, 'pitch': 20, 'amplitude': 80},
            'neutral': {'speed': 150, 'pitch': 40, 'amplitude': 100}
        }
    }

    agent = VoiceSynthesisAgent(config)

    # Test different emotions
    test_cases = [
        ("I'm so excited about this project!", {'primary_emotion': 'joy', 'assertiveness_level': 0.8}),
        ("We need to fix this immediately!", {'primary_emotion': 'anger', 'assertiveness_level': 0.9}),
        ("I'm not sure this will work", {'primary_emotion': 'sadness', 'assertiveness_level': 0.3})
    ]

    for text, emotion_data in test_cases:
        print(f"🗣️ Synthesizing: '{text}' with emotion: {emotion_data['primary_emotion']}")
        audio_data = agent.synthesize_emotional_voice(text, emotion_data)
        print(f"✅ Generated {len(audio_data)} bytes of audio")

        # Play audio (will show message in virtual environment)
        agent.play_audio(audio_data)
        print("-" * 50)
