"""
Real-Time Audio Manager
Handles continuous microphone input and speaker output
"""
import pyaudio
import wave
import threading
import queue
import time
import numpy as np
from typing import Callable, Optional, Dict, Any
import tempfile
import os

class RealTimeAudioManager:
    """Manages real-time audio input/output for UE system"""
    
    def __init__(self, config: dict):
        self.config = config
        
        # Audio parameters
        self.sample_rate = config.get('sample_rate', 16000)
        self.channels = config.get('channels', 1)
        self.chunk_size = config.get('chunk_size', 1024)
        self.input_device = config.get('input_device', None)
        self.output_device = config.get('output_device', None)
        
        # PyAudio setup
        self.audio = pyaudio.PyAudio()
        self.input_stream = None
        self.output_stream = None
        
        # Threading and queues
        self.is_recording = False
        self.is_playing = False
        self.audio_queue = queue.Queue()
        self.playback_queue = queue.Queue()
        
        # Callbacks
        self.audio_callback: Optional[Callable] = None
        
        # Voice Activity Detection
        self.vad_threshold = 0.02
        self.silence_duration = 2.0  # seconds
        self.min_audio_duration = 1.0  # seconds
        
        print("🎤 Real-Time Audio Manager initialized")
        self._list_audio_devices()
    
    def _list_audio_devices(self):
        """List available audio devices"""
        print("🔍 Available audio devices:")
        for i in range(self.audio.get_device_count()):
            device_info = self.audio.get_device_info_by_index(i)
            print(f"  Device {i}: {device_info['name']} "
                  f"(inputs: {device_info['maxInputChannels']}, "
                  f"outputs: {device_info['maxOutputChannels']})")
    
    def set_audio_callback(self, callback: Callable[[bytes], None]):
        """Set callback function for processing captured audio"""
        self.audio_callback = callback
    
    def start_continuous_recording(self):
        """Start continuous audio recording with VAD"""
        if self.is_recording:
            print("⚠️ Already recording")
            return
        
        try:
            # Open input stream
            self.input_stream = self.audio.open(
                format=pyaudio.paInt16,
                channels=self.channels,
                rate=self.sample_rate,
                input=True,
                input_device_index=self.input_device,
                frames_per_buffer=self.chunk_size,
                stream_callback=self._audio_input_callback
            )
            
            self.is_recording = True
            
            # Start processing thread
            self.processing_thread = threading.Thread(target=self._process_audio_queue)
            self.processing_thread.daemon = True
            self.processing_thread.start()
            
            print("🔴 Started continuous recording with VAD")
            
        except Exception as e:
            print(f"❌ Failed to start recording: {e}")
    
    def _audio_input_callback(self, in_data, frame_count, time_info, status):
        """PyAudio callback for input stream"""
        if self.is_recording:
            self.audio_queue.put(in_data)
        return (None, pyaudio.paContinue)
    
    def _process_audio_queue(self):
        """Process audio queue with Voice Activity Detection"""
        audio_buffer = []
        silence_counter = 0
        is_speaking = False
        
        while self.is_recording:
            try:
                # Get audio chunk
                audio_chunk = self.audio_queue.get(timeout=0.1)
                
                # Convert to numpy array for VAD
                audio_array = np.frombuffer(audio_chunk, dtype=np.int16)
                
                # Simple VAD based on energy
                energy = np.mean(np.abs(audio_array)) / 32768.0  # Normalize
                
                if energy > self.vad_threshold:
                    # Voice detected
                    if not is_speaking:
                        print("🗣️ Voice detected, starting capture...")
                        is_speaking = True
                        audio_buffer = []
                    
                    audio_buffer.append(audio_chunk)
                    silence_counter = 0
                    
                else:
                    # Silence detected
                    if is_speaking:
                        silence_counter += 1
                        audio_buffer.append(audio_chunk)
                        
                        # Check if silence duration reached
                        silence_duration = silence_counter * self.chunk_size / self.sample_rate
                        
                        if silence_duration >= self.silence_duration:
                            # End of speech detected
                            total_duration = len(audio_buffer) * self.chunk_size / self.sample_rate
                            
                            if total_duration >= self.min_audio_duration:
                                print(f"✅ Speech captured ({total_duration:.1f}s), processing...")
                                
                                # Combine audio chunks
                                complete_audio = b''.join(audio_buffer)
                                
                                # Send to callback for processing
                                if self.audio_callback:
                                    threading.Thread(
                                        target=self.audio_callback,
                                        args=(complete_audio,),
                                        daemon=True
                                    ).start()
                            
                            # Reset for next speech
                            is_speaking = False
                            audio_buffer = []
                            silence_counter = 0
                            print("👂 Listening for voice...")
                
            except queue.Empty:
                continue
            except Exception as e:
                print(f"❌ Audio processing error: {e}")
    
    def play_audio_data(self, audio_data: bytes):
        """Play audio data through speakers"""
        try:
            # Write to temporary file
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
                temp_file.write(audio_data)
                temp_file.flush()
                
                # Open and read WAV file
                wf = wave.open(temp_file.name, 'rb')
                
                # Open output stream
                output_stream = self.audio.open(
                    format=self.audio.get_format_from_width(wf.getsampwidth()),
                    channels=wf.getnchannels(),
                    rate=wf.getframerate(),
                    output=True,
                    output_device_index=self.output_device
                )
                
                # Play audio
                chunk_size = 1024
                data = wf.readframes(chunk_size)
                
                while data:
                    output_stream.write(data)
                    data = wf.readframes(chunk_size)
                
                # Clean up
                output_stream.stop_stream()
                output_stream.close()
                wf.close()
                
                # Remove temp file
                os.unlink(temp_file.name)
                
                print("🔊 Audio playback completed")
                
        except Exception as e:
            print(f"❌ Audio playback error: {e}")
    
    def stop_recording(self):
        """Stop continuous recording"""
        if not self.is_recording:
            return
        
        self.is_recording = False
        
        if self.input_stream:
            self.input_stream.stop_stream()
            self.input_stream.close()
            self.input_stream = None
        
        print("⏹️ Stopped recording")
    
    def get_audio_levels(self) -> Dict[str, float]:
        """Get current audio input levels"""
        try:
            if not self.audio_queue.empty():
                recent_audio = self.audio_queue.get_nowait()
                audio_array = np.frombuffer(recent_audio, dtype=np.int16)
                
                return {
                    'volume': float(np.mean(np.abs(audio_array))) / 32768.0,
                    'peak': float(np.max(np.abs(audio_array))) / 32768.0,
                    'rms': float(np.sqrt(np.mean(audio_array ** 2))) / 32768.0
                }
        except:
            pass
        
        return {'volume': 0.0, 'peak': 0.0, 'rms': 0.0}
    
    def cleanup(self):
        """Clean up audio resources"""
        self.stop_recording()
        self.audio.terminate()
        print("🧹 Audio manager cleaned up")

if __name__ == "__main__":
    # Test the real-time audio manager
    def test_audio_callback(audio_data: bytes):
        print(f"📨 Received audio: {len(audio_data)} bytes")
        # Here you would normally send to the UE pipeline
    
    config = {
        'sample_rate': 16000,
        'channels': 1,
        'chunk_size': 1024
    }
    
    audio_manager = RealTimeAudioManager(config)
    audio_manager.set_audio_callback(test_audio_callback)
    
    print("🎤 Starting 10-second audio test...")
    print("👄 Say something!")
    
    audio_manager.start_continuous_recording()
    
    try:
        time.sleep(10)
    except KeyboardInterrupt:
        pass
    
    audio_manager.cleanup()
    print("✅ Audio test completed")
