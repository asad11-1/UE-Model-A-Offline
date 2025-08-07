"""
User Profile Management System for UE Translator
Handles Speaker and Listener profiles with voice cloning support
"""

import json
import time
from pathlib import Path
from typing import Dict, List, Optional
import uuid

class UserProfileManager:
    """Manages speaker and listener profiles for UE Translator"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.profiles_path = Path(config.get('profiles_base_path', 'data/profiles'))
        self.profiles_path.mkdir(parents=True, exist_ok=True)
        
        self.speaker_profiles = {}
        self.listener_profiles = {}
        
        self.load_all_profiles()
        print(f"👥 User Profile Manager initialized")
        print(f"   📁 Profiles path: {self.profiles_path}")
        print(f"   🎤 Speaker profiles: {len(self.speaker_profiles)}")
        print(f"   👂 Listener profiles: {len(self.listener_profiles)}")
    
    def create_speaker_profile(self, name: str, voice_sample_path: str, 
                             languages: List[str], characteristics: Dict) -> Dict:
        """Create a new speaker profile"""
        print(f"🎤 Creating speaker profile: {name}")
        
        profile_id = str(uuid.uuid4())[:8]
        
        speaker_profile = {
            "id": profile_id,
            "type": "speaker",
            "name": name,
            "created_at": time.time(),
            "voice_sample_path": str(voice_sample_path),
            "languages": languages,
            "primary_language": languages[0] if languages else "en",
            "characteristics": {
                "voice_type": characteristics.get("voice_type", "neutral"),
                "speaking_speed": characteristics.get("speaking_speed", 1.0),
                "pitch_preference": characteristics.get("pitch_preference", "natural"),
                "accent": characteristics.get("accent", "standard"),
                "age_group": characteristics.get("age_group", "adult"),
                "gender": characteristics.get("gender", "neutral")
            },
            "settings": {
                "emotion_sensitivity": 0.8,
                "voice_cloning_quality": "high",
                "background_noise_filter": True,
                "auto_emotion_detection": True
            },
            "usage_stats": {
                "sessions_count": 0,
                "total_translations": 0,
                "favorite_target_languages": [],
                "last_used": None
            }
        }
        
        # Save speaker profile
        self.speaker_profiles[profile_id] = speaker_profile
        self.save_speaker_profile(profile_id)
        
        print(f"   ✅ Speaker profile created with ID: {profile_id}")
        return speaker_profile
    
    def create_listener_profile(self, name: str, preferred_language: str,
                              listening_preferences: Dict) -> Dict:
        """Create a new listener profile"""
        print(f"👂 Creating listener profile: {name}")
        
        profile_id = str(uuid.uuid4())[:8]
        
        listener_profile = {
            "id": profile_id,
            "type": "listener", 
            "name": name,
            "created_at": time.time(),
            "preferred_language": preferred_language,
            "secondary_languages": listening_preferences.get("secondary_languages", []),
            "preferences": {
                "voice_speed": listening_preferences.get("voice_speed", 1.0),
                "voice_pitch": listening_preferences.get("voice_pitch", "original"),
                "accent_preference": listening_preferences.get("accent_preference", "original"),
                "emotion_intensity": listening_preferences.get("emotion_intensity", 0.8),
                "subtitle_display": listening_preferences.get("subtitle_display", True),
                "audio_quality": listening_preferences.get("audio_quality", "high")
            },
            "accessibility": {
                "hearing_assistance": listening_preferences.get("hearing_assistance", False),
                "subtitle_size": listening_preferences.get("subtitle_size", "medium"),
                "high_contrast": listening_preferences.get("high_contrast", False),
                "audio_description": listening_preferences.get("audio_description", False)
            },
            "usage_stats": {
                "sessions_count": 0,
                "total_listened_minutes": 0,
                "preferred_speakers": [],
                "last_used": None
            }
        }
        
        # Save listener profile
        self.listener_profiles[profile_id] = listener_profile
        self.save_listener_profile(profile_id)
        
        print(f"   ✅ Listener profile created with ID: {profile_id}")
        return listener_profile
    
    def create_session_config(self, speaker_id: str, listener_ids: List[str]) -> Dict:
        """Create a session configuration with one speaker and multiple listeners"""
        print(f"🎯 Creating session: 1 speaker → {len(listener_ids)} listeners")
        
        if speaker_id not in self.speaker_profiles:
            raise ValueError(f"Speaker profile '{speaker_id}' not found")
        
        # Validate listener profiles
        valid_listeners = []
        for listener_id in listener_ids:
            if listener_id in self.listener_profiles:
                valid_listeners.append(listener_id)
            else:
                print(f"   ⚠️ Listener profile '{listener_id}' not found, skipping")
        
        if not valid_listeners:
            raise ValueError("No valid listener profiles found")
        
        session_id = str(uuid.uuid4())[:8]
        
        session_config = {
            "session_id": session_id,
            "created_at": time.time(),
            "speaker": {
                "profile_id": speaker_id,
                "profile": self.speaker_profiles[speaker_id]
            },
            "listeners": [
                {
                    "profile_id": listener_id,
                    "profile": self.listener_profiles[listener_id],
                    "target_language": self.listener_profiles[listener_id]["preferred_language"]
                }
                for listener_id in valid_listeners
            ],
            "translation_pairs": [
                {
                    "source": self.speaker_profiles[speaker_id]["primary_language"],
                    "target": self.listener_profiles[listener_id]["preferred_language"],
                    "listener_id": listener_id
                }
                for listener_id in valid_listeners
            ],
            "session_settings": {
                "real_time_mode": True,
                "voice_cloning_enabled": True,
                "emotion_preservation": True,
                "quality_mode": "high",
                "latency_mode": "low"
            }
        }
        
        print(f"   ✅ Session created with ID: {session_id}")
        print(f"   🎤 Speaker: {self.speaker_profiles[speaker_id]['name']}")
        print(f"   👂 Listeners:")
        for listener in session_config["listeners"]:
            print(f"      • {listener['profile']['name']} ({listener['target_language']})")
        
        return session_config
    
    def get_translation_workflow(self, session_config: Dict) -> Dict:
        """Get the complete translation workflow for a session"""
        return {
            "workflow_steps": [
                {
                    "step": 1,
                    "name": "Audio Capture",
                    "description": f"Capture speech from {session_config['speaker']['profile']['name']}",
                    "input": "Microphone audio",
                    "output": "Audio data"
                },
                {
                    "step": 2,
                    "name": "Speech Recognition", 
                    "description": f"Transcribe {session_config['speaker']['profile']['primary_language']} speech",
                    "input": "Audio data",
                    "output": "Text transcription"
                },
                {
                    "step": 3,
                    "name": "Emotion Analysis",
                    "description": "Detect emotional context",
                    "input": "Text transcription + Audio features", 
                    "output": "Emotion metadata"
                },
                {
                    "step": 4,
                    "name": "Multi-Language Translation",
                    "description": f"Translate to {len(session_config['listeners'])} target languages",
                    "input": "Text + Emotion context",
                    "output": "Translated texts"
                },
                {
                    "step": 5,
                    "name": "Voice Cloning",
                    "description": f"Clone {session_config['speaker']['profile']['name']}'s voice",
                    "input": "Translated texts + Speaker voice profile",
                    "output": "Cloned audio for each language"
                },
                {
                    "step": 6,
                    "name": "Audio Delivery",
                    "description": "Deliver personalized audio to each listener",
                    "input": "Cloned audio files",
                    "output": "Audio playback for each listener"
                }
            ],
            "translation_matrix": session_config["translation_pairs"],
            "estimated_latency": "2-3 seconds per translation",
            "quality_settings": session_config["session_settings"]
        }
    
    def save_speaker_profile(self, profile_id: str):
        """Save speaker profile to disk"""
        if profile_id in self.speaker_profiles:
            profile_path = self.profiles_path / "speakers" / f"{profile_id}.json"
            profile_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(profile_path, 'w') as f:
                json.dump(self.speaker_profiles[profile_id], f, indent=2)
    
    def save_listener_profile(self, profile_id: str):
        """Save listener profile to disk"""
        if profile_id in self.listener_profiles:
            profile_path = self.profiles_path / "listeners" / f"{profile_id}.json"
            profile_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(profile_path, 'w') as f:
                json.dump(self.listener_profiles[profile_id], f, indent=2)
    
    def load_all_profiles(self):
        """Load all existing profiles"""
        # Load speaker profiles
        speakers_dir = self.profiles_path / "speakers"
        if speakers_dir.exists():
            for profile_file in speakers_dir.glob("*.json"):
                try:
                    with open(profile_file, 'r') as f:
                        profile = json.load(f)
                        self.speaker_profiles[profile["id"]] = profile
                except Exception as e:
                    print(f"   ⚠️ Error loading speaker profile {profile_file}: {e}")
        
        # Load listener profiles
        listeners_dir = self.profiles_path / "listeners"
        if listeners_dir.exists():
            for profile_file in listeners_dir.glob("*.json"):
                try:
                    with open(profile_file, 'r') as f:
                        profile = json.load(f)
                        self.listener_profiles[profile["id"]] = profile
                except Exception as e:
                    print(f"   ⚠️ Error loading listener profile {profile_file}: {e}")
    
    def get_all_speakers(self) -> List[Dict]:
        """Get all speaker profiles"""
        return list(self.speaker_profiles.values())
    
    def get_all_listeners(self) -> List[Dict]:
        """Get all listener profiles"""
        return list(self.listener_profiles.values())
    
    def update_usage_stats(self, profile_id: str, profile_type: str, session_data: Dict):
        """Update usage statistics for a profile"""
        if profile_type == "speaker" and profile_id in self.speaker_profiles:
            profile = self.speaker_profiles[profile_id]
            profile["usage_stats"]["sessions_count"] += 1
            profile["usage_stats"]["total_translations"] += session_data.get("translation_count", 0)
            profile["usage_stats"]["last_used"] = time.time()
            self.save_speaker_profile(profile_id)
            
        elif profile_type == "listener" and profile_id in self.listener_profiles:
            profile = self.listener_profiles[profile_id]
            profile["usage_stats"]["sessions_count"] += 1
            profile["usage_stats"]["total_listened_minutes"] += session_data.get("duration_minutes", 0)
            profile["usage_stats"]["last_used"] = time.time()
            self.save_listener_profile(profile_id)
