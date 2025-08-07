"""
Universal Emotional Translator - LIVE GUI
Live microphone recording and real-time translation
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import customtkinter as ctk
import sqlite3
import json
import os
import sys
from pathlib import Path
import threading
import time
import wave
import numpy as np
from datetime import datetime
from typing import Dict, List, Optional

# Audio recording
try:
    import sounddevice as sd
    import soundfile as sf
    AUDIO_AVAILABLE = True
    print("✅ Audio recording available")
except ImportError:
    AUDIO_AVAILABLE = False
    print("❌ Audio recording not available - install sounddevice")

# Add src to path
sys.path.append(str(Path(__file__).parent.parent))

# Import our system components
from agents.emotion_analysis_agent import EmotionAnalysisAgent
from agents.translation_agent import TranslationAgent
from agents.voice_cloning_agent import AdvancedVoiceCloningAgent
from faster_whisper import WhisperModel

# Set appearance
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class UETranslatorDatabase:
    """SQLite database manager for offline storage"""
    
    def __init__(self, db_path: str = "../data/ue_translator.db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self._init_database()
    
    def _init_database(self):
        """Initialize SQLite database with required tables"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS profiles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL,
                    language TEXT NOT NULL,
                    average_emotions TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            conn.execute('''
                CREATE TABLE IF NOT EXISTS listeners (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    profile_id INTEGER,
                    name TEXT NOT NULL,
                    language TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (profile_id) REFERENCES profiles (id)
                )
            ''')
            
            conn.execute('''
                CREATE TABLE IF NOT EXISTS translation_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    profile_id INTEGER,
                    original_text TEXT,
                    original_language TEXT,
                    emotion TEXT,
                    confidence REAL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (profile_id) REFERENCES profiles (id)
                )
            ''')
    
    def create_profile(self, name: str, language: str, average_emotions: str = "") -> int:
        """Create a new profile"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                "INSERT INTO profiles (name, language, average_emotions) VALUES (?, ?, ?)",
                (name, language, average_emotions)
            )
            return cursor.lastrowid
    
    def get_profiles(self) -> List[Dict]:
        """Get all profiles"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("SELECT * FROM profiles ORDER BY name")
            return [dict(row) for row in cursor.fetchall()]
    
    def update_profile(self, profile_id: int, name: str, language: str, average_emotions: str = ""):
        """Update a profile"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "UPDATE profiles SET name=?, language=?, average_emotions=?, updated_at=CURRENT_TIMESTAMP WHERE id=?",
                (name, language, average_emotions, profile_id)
            )
    
    def delete_profile(self, profile_id: int):
        """Delete a profile and its listeners"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("DELETE FROM listeners WHERE profile_id=?", (profile_id,))
            conn.execute("DELETE FROM profiles WHERE id=?", (profile_id,))
    
    def add_listener(self, profile_id: Optional[int], name: str, language: str) -> int:
        """Add a listener to a profile"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                "INSERT INTO listeners (profile_id, name, language) VALUES (?, ?, ?)",
                (profile_id, name, language)
            )
            return cursor.lastrowid
    
    def get_listeners(self, profile_id: Optional[int]) -> List[Dict]:
        """Get listeners for a profile"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("SELECT * FROM listeners WHERE profile_id=? OR profile_id IS NULL ORDER BY name", (profile_id,))
            return [dict(row) for row in cursor.fetchall()]
    
    def delete_listener(self, listener_id: int):
        """Delete a listener"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("DELETE FROM listeners WHERE id=?", (listener_id,))

class LiveAudioRecorder:
    """Live microphone recording for real-time translation"""
    
    def __init__(self, sample_rate=16000, channels=1):
        self.sample_rate = sample_rate
        self.channels = channels
        self.is_recording = False
        self.recorded_audio = []
        self.audio_thread = None
    
    def start_recording(self):
        """Start live microphone recording"""
        if not AUDIO_AVAILABLE:
            raise Exception("Audio recording not available")
        
        self.is_recording = True
        self.recorded_audio = []
        
        def audio_callback(indata, frames, time, status):
            if self.is_recording:
                self.recorded_audio.extend(indata.copy())
        
        # Start recording in a separate thread
        def record():
            try:
                with sd.InputStream(
                    callback=audio_callback,
                    samplerate=self.sample_rate,
                    channels=self.channels,
                    dtype=np.float32
                ):
                    while self.is_recording:
                        time.sleep(0.1)
            except Exception as e:
                print(f"❌ Recording error: {e}")
        
        self.audio_thread = threading.Thread(target=record, daemon=True)
        self.audio_thread.start()
        print("🎤 Started live recording...")
    
    def stop_recording(self) -> Optional[str]:
        """Stop recording and save audio file"""
        if not self.is_recording:
            return None
        
        self.is_recording = False
        
        if self.audio_thread:
            self.audio_thread.join(timeout=1.0)
        
        if not self.recorded_audio:
            print("⚠️ No audio recorded")
            return None
        
        # Convert to numpy array
        audio_data = np.array(self.recorded_audio, dtype=np.float32)
        
        # Save to temporary file
        temp_file = "../data/audio/temp_recording.wav"
        os.makedirs(os.path.dirname(temp_file), exist_ok=True)
        
        sf.write(temp_file, audio_data, self.sample_rate)
        
        duration = len(audio_data) / self.sample_rate
        print(f"🎤 Recording stopped: {duration:.2f}s saved to {temp_file}")
        
        return temp_file

class UETranslatorGUI:
    """LIVE Universal Emotional Translator GUI"""
    
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("Universal Emotional Translator - LIVE")
        self.root.geometry("1400x900")
        
        # Database
        self.db = UETranslatorDatabase()
        
        # Current state
        self.current_profile = None
        self.current_listeners = []
        self.is_guest = False
        self.is_recording = False
        
        # Audio recorder
        self.audio_recorder = LiveAudioRecorder()
        
        # AI Components
        self.whisper_model = None
        self.emotion_agent = None
        self.voice_agent = None
        self.ai_ready = False
        
        # UI Components
        self.main_frame = None
        self.content_frame = None
        
        # Languages supported
        self.languages = {
            'en': 'English',
            'es': 'Spanish',
            'fr': 'French',
            'de': 'German',
            'hi': 'Hindi',
            'it': 'Italian',
            'pt': 'Portuguese',
            'ru': 'Russian',
            'zh': 'Chinese',
            'ja': 'Japanese',
            'ko': 'Korean',
            'ar': 'Arabic'
        }
        
        self._initialize_ai_components()
        self._create_main_interface()
        
    def _initialize_ai_components(self):
        """Initialize AI components in background"""
        def init_ai():
            try:
                print("🤖 Initializing AI components...")
                
                # Initialize Whisper
                self.whisper_model = WhisperModel("base", device="cpu", compute_type="int8")
                
                # Initialize Emotion Analysis
                emotion_config = {
                    "text_model_path": "../models/emotion_models/text-emotion-roberta",
                    "speech_model_path": "../models/emotion_models/speech-emotion-wav2vec2"
                }
                self.emotion_agent = EmotionAnalysisAgent(emotion_config)
                
                # Initialize Voice Cloning
                voice_config = {'sample_rate': 22050}
                self.voice_agent = AdvancedVoiceCloningAgent(voice_config)
                
                self.ai_ready = True
                print("✅ AI components ready!")
                
            except Exception as e:
                print(f"❌ AI initialization failed: {e}")
                self.ai_ready = False
        
        # Run in background thread
        threading.Thread(target=init_ai, daemon=True).start()
    
    def _create_main_interface(self):
        """Create the main interface"""
        # Main container
        self.main_frame = ctk.CTkFrame(self.root)
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Header
        header_frame = ctk.CTkFrame(self.main_frame)
        header_frame.pack(fill="x", padx=20, pady=(20, 10))
        
        title_label = ctk.CTkLabel(
            header_frame,
            text="🌍 Universal Emotional Translator - LIVE",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title_label.pack(pady=20)
        
        subtitle_label = ctk.CTkLabel(
            header_frame,
            text="Real-time Voice Translation with Emotional Intelligence",
            font=ctk.CTkFont(size=16)
        )
        subtitle_label.pack(pady=(0, 20))
        
        # AI Status indicator
        self.ai_status_label = ctk.CTkLabel(
            header_frame,
            text="🤖 Initializing AI...",
            font=ctk.CTkFont(size=12)
        )
        self.ai_status_label.pack(pady=5)
        
        # Check AI status periodically
        self._update_ai_status()
        
        # Content frame
        self.content_frame = ctk.CTkFrame(self.main_frame)
        self.content_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Show home screen
        self._show_home_screen()
    
    def _update_ai_status(self):
        """Update AI status indicator"""
        if self.ai_ready:
            self.ai_status_label.configure(text="✅ AI Ready", text_color="green")
        else:
            self.ai_status_label.configure(text="🤖 Loading AI...", text_color="orange")
            # Check again in 2 seconds
            self.root.after(2000, self._update_ai_status)
    
    def _clear_content(self):
        """Clear content frame"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
    
    def _show_home_screen(self):
        """Show the home screen with profile options"""
        self._clear_content()
        
        # Welcome message
        welcome_frame = ctk.CTkFrame(self.content_frame)
        welcome_frame.pack(pady=40, padx=40)
        
        welcome_label = ctk.CTkLabel(
            welcome_frame,
            text="Welcome to LIVE Universal Emotional Translator",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        welcome_label.pack(pady=20)
        
        description_label = ctk.CTkLabel(
            welcome_frame,
            text="Speak directly into your microphone for real-time translation",
            font=ctk.CTkFont(size=14)
        )
        description_label.pack(pady=(0, 20))
        
        # Buttons frame
        buttons_frame = ctk.CTkFrame(self.content_frame)
        buttons_frame.pack(pady=20)
        
        # Guest mode button
        guest_btn = ctk.CTkButton(
            buttons_frame,
            text="🎤 Start as Guest",
            font=ctk.CTkFont(size=18, weight="bold"),
            height=60,
            width=250,
            command=self._start_guest_mode
        )
        guest_btn.pack(pady=10, padx=20, side="left")
        
        # Profile mode button
        profile_btn = ctk.CTkButton(
            buttons_frame,
            text="👤 Manage Profiles",
            font=ctk.CTkFont(size=18, weight="bold"),
            height=60,
            width=250,
            command=self._show_profile_management
        )
        profile_btn.pack(pady=10, padx=20, side="left")
        
        # Existing profiles
        profiles = self.db.get_profiles()
        if profiles:
            profiles_frame = ctk.CTkFrame(self.content_frame)
            profiles_frame.pack(fill="both", expand=True, pady=20, padx=40)
            
            profiles_label = ctk.CTkLabel(
                profiles_frame,
                text="Recent Profiles",
                font=ctk.CTkFont(size=18, weight="bold")
            )
            profiles_label.pack(pady=(20, 10))
            
            # Profile list
            for profile in profiles[:5]:  # Show last 5 profiles
                profile_frame = ctk.CTkFrame(profiles_frame)
                profile_frame.pack(fill="x", pady=5, padx=20)
                
                profile_info = ctk.CTkLabel(
                    profile_frame,
                    text=f"👤 {profile['name']} ({self.languages.get(profile['language'], profile['language'])})",
                    font=ctk.CTkFont(size=14)
                )
                profile_info.pack(side="left", pady=15, padx=15)
                
                select_btn = ctk.CTkButton(
                    profile_frame,
                    text="Select",
                    width=100,
                    height=35,
                    command=lambda p=profile: self._select_profile(p)
                )
                select_btn.pack(side="right", pady=10, padx=5)
                
                edit_btn = ctk.CTkButton(
                    profile_frame,
                    text="Edit",
                    width=80,
                    height=35,
                    command=lambda p=profile: self._edit_profile(p)
                )
                edit_btn.pack(side="right", pady=10, padx=5)
                
                delete_btn = ctk.CTkButton(
                    profile_frame,
                    text="Delete",
                    width=80,
                    height=35,
                    fg_color="red",
                    command=lambda p=profile: self._delete_profile(p)
                )
                delete_btn.pack(side="right", pady=10, padx=5)
    
    def _start_guest_mode(self):
        """Start in guest mode"""
        self.is_guest = True
        self.current_profile = None
        self._show_translation_interface()
    
    def _show_profile_management(self):
        """Show profile management screen"""
        self._clear_content()
        
        # Header
        header_label = ctk.CTkLabel(
            self.content_frame,
            text="Profile Management",
            font=ctk.CTkFont(size=22, weight="bold")
        )
        header_label.pack(pady=20)
        
        # Add new profile button
        add_btn = ctk.CTkButton(
            self.content_frame,
            text="➕ Add New Profile",
            font=ctk.CTkFont(size=16, weight="bold"),
            height=50,
            command=self._show_add_profile
        )
        add_btn.pack(pady=15)
        
        # Back button
        back_btn = ctk.CTkButton(
            self.content_frame,
            text="🏠 Back to Home",
            height=40,
            command=self._show_home_screen
        )
        back_btn.pack(pady=15)
    
    def _show_add_profile(self):
        """Show add profile dialog"""
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("Add Profile")
        dialog.geometry("450x350")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Center the dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (450 // 2)
        y = (dialog.winfo_screenheight() // 2) - (350 // 2)
        dialog.geometry(f"450x350+{x}+{y}")
        
        # Name field
        name_label = ctk.CTkLabel(dialog, text="Profile Name:", font=ctk.CTkFont(size=14, weight="bold"))
        name_label.pack(pady=15)
        name_entry = ctk.CTkEntry(dialog, width=350, height=40)
        name_entry.pack(pady=10)
        
        # Language field
        lang_label = ctk.CTkLabel(dialog, text="Primary Language:", font=ctk.CTkFont(size=14, weight="bold"))
        lang_label.pack(pady=15)
        lang_var = tk.StringVar(value="en")
        lang_combo = ctk.CTkComboBox(
            dialog,
            values=[f"{code} - {name}" for code, name in self.languages.items()],
            variable=lang_var,
            width=350,
            height=40
        )
        lang_combo.pack(pady=10)
        
        # Buttons
        button_frame = ctk.CTkFrame(dialog)
        button_frame.pack(pady=30)
        
        def save_profile():
            name = name_entry.get().strip()
            language_selection = lang_var.get()
            language = language_selection.split(" - ")[0]  # Extract code
            
            if not name:
                messagebox.showerror("Error", "Profile name is required")
                return
            
            try:
                self.db.create_profile(name, language)
                dialog.destroy()
                self._show_home_screen()
                messagebox.showinfo("Success", f"Profile '{name}' created successfully!")
            except sqlite3.IntegrityError:
                messagebox.showerror("Error", f"Profile '{name}' already exists")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to create profile: {e}")
        
        save_btn = ctk.CTkButton(
            button_frame, 
            text="💾 Save Profile", 
            command=save_profile,
            width=130,
            height=40
        )
        save_btn.pack(side="left", padx=10)
        
        cancel_btn = ctk.CTkButton(
            button_frame, 
            text="❌ Cancel", 
            command=dialog.destroy,
            width=130,
            height=40
        )
        cancel_btn.pack(side="left", padx=10)
    
    def _select_profile(self, profile: Dict):
        """Select a profile and go to translation interface"""
        self.current_profile = profile
        self.is_guest = False
        self._show_translation_interface()
    
    def _edit_profile(self, profile: Dict):
        """Edit a profile (similar to add but with pre-filled values)"""
        # Implementation similar to _show_add_profile but with existing data
        messagebox.showinfo("Edit Profile", f"Edit functionality for '{profile['name']}' - To be implemented")
    
    def _delete_profile(self, profile: Dict):
        """Delete a profile"""
        if messagebox.askyesno("Confirm Delete", f"Delete profile '{profile['name']}' and all its listeners?"):
            self.db.delete_profile(profile['id'])
            self._show_home_screen()
            messagebox.showinfo("Deleted", f"Profile '{profile['name']}' deleted successfully.")
    
    def _show_translation_interface(self):
        """Show the LIVE translation interface"""
        self._clear_content()
        
        # Header with profile info
        header_frame = ctk.CTkFrame(self.content_frame)
        header_frame.pack(fill="x", pady=(0, 20))
        
        if self.is_guest:
            profile_text = "🎤 Guest Mode - Live Translation"
        else:
            profile_text = f"👤 {self.current_profile['name']} ({self.languages.get(self.current_profile['language'])})"
        
        profile_label = ctk.CTkLabel(
            header_frame,
            text=profile_text,
            font=ctk.CTkFont(size=18, weight="bold")
        )
        profile_label.pack(side="left", pady=15, padx=20)
        
        # Back button
        back_btn = ctk.CTkButton(
            header_frame,
            text="🏠 Home",
            width=120,
            height=40,
            command=self._show_home_screen
        )
        back_btn.pack(side="right", pady=15, padx=20)
        
        # Main translation area - horizontal layout
        main_content = ctk.CTkFrame(self.content_frame)
        main_content.pack(fill="both", expand=True)
        
        # Left panel - Controls (wider)
        left_panel = ctk.CTkFrame(main_content, width=450)
        left_panel.pack(side="left", fill="both", expand=False, padx=(10, 5), pady=10)
        left_panel.pack_propagate(False)
        
        # LIVE Recording controls
        controls_label = ctk.CTkLabel(
            left_panel,
            text="🎤 LIVE Translation Controls",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        controls_label.pack(pady=15)
        
        # Recording status
        self.recording_status = ctk.CTkLabel(
            left_panel,
            text="🔴 Ready to Record",
            font=ctk.CTkFont(size=14)
        )
        self.recording_status.pack(pady=5)
        
        # Start/Stop translation button
        self.start_btn = ctk.CTkButton(
            left_panel,
            text="🎤 START SPEAKING",
            font=ctk.CTkFont(size=18, weight="bold"),
            height=60,
            fg_color="green",
            command=self._toggle_recording
        )
        self.start_btn.pack(pady=20, padx=20, fill="x")
        
        # Instructions
        instructions_label = ctk.CTkLabel(
            left_panel,
            text="Instructions:\n1. Click 'START SPEAKING'\n2. Speak into microphone\n3. Click 'STOP' when finished\n4. See translations below",
            font=ctk.CTkFont(size=12),
            justify="left"
        )
        instructions_label.pack(pady=10)
        
        # Listeners section
        listeners_label = ctk.CTkLabel(
            left_panel,
            text="👥 Listeners",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        listeners_label.pack(pady=(30, 10))
        
        # Add listener button
        add_listener_btn = ctk.CTkButton(
            left_panel,
            text="➕ Add Listener",
            height=40,
            command=self._show_add_listener
        )
        add_listener_btn.pack(pady=10)
        
        # Listeners list frame
        self.listeners_frame = ctk.CTkScrollableFrame(left_panel, height=250)
        self.listeners_frame.pack(fill="both", expand=True, pady=15, padx=15)
        
        # Right panel - Results (wider)
        right_panel = ctk.CTkFrame(main_content)
        right_panel.pack(side="right", fill="both", expand=True, padx=(5, 10), pady=10)
        
        # Results header
        results_header = ctk.CTkFrame(right_panel)
        results_header.pack(fill="x", pady=(10, 0))
        
        results_label = ctk.CTkLabel(
            results_header,
            text="🎯 Translation Results",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        results_label.pack(pady=10)
        
        # Original speech section
        original_frame = ctk.CTkFrame(right_panel)
        original_frame.pack(fill="x", pady=10, padx=10)
        
        original_label = ctk.CTkLabel(
            original_frame,
            text="🎵 Original Speech",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        original_label.pack(pady=10)
        
        self.original_text_label = ctk.CTkLabel(
            original_frame, 
            text="Waiting for speech...",
            font=ctk.CTkFont(size=12),
            wraplength=400
        )
        self.original_text_label.pack(pady=5)
        
        # Emotion results
        emotion_frame = ctk.CTkFrame(right_panel)
        emotion_frame.pack(fill="x", pady=10, padx=10)
        
        emotion_label = ctk.CTkLabel(
            emotion_frame,
            text="🎭 Emotional Analysis",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        emotion_label.pack(pady=10)
        
        self.emotion_result_label = ctk.CTkLabel(
            emotion_frame, 
            text="No emotion detected yet...",
            font=ctk.CTkFont(size=12)
        )
        self.emotion_result_label.pack(pady=5)
        
        # Cloned voices section
        cloned_label = ctk.CTkLabel(
            right_panel,
            text="🎪 Translated Voices",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        cloned_label.pack(pady=(20, 10))
        
        self.cloned_voices_frame = ctk.CTkScrollableFrame(right_panel, height=350)
        self.cloned_voices_frame.pack(fill="both", expand=True, pady=10, padx=10)
        
        # Load existing listeners for profile
        if not self.is_guest and self.current_profile:
            self._load_profile_listeners()
        
        # Update interface state
        self._update_translation_interface()
    
    def _show_add_listener(self):
        """Show add listener dialog"""
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("Add Listener")
        dialog.geometry("450x300")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Center dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (450 // 2)
        y = (dialog.winfo_screenheight() // 2) - (300 // 2)
        dialog.geometry(f"450x300+{x}+{y}")
        
        # Name field
        name_label = ctk.CTkLabel(dialog, text="Listener Name:", font=ctk.CTkFont(size=14, weight="bold"))
        name_label.pack(pady=15)
        name_entry = ctk.CTkEntry(dialog, width=350, height=40)
        name_entry.pack(pady=10)
        
        # Language field
        lang_label = ctk.CTkLabel(dialog, text="Target Language:", font=ctk.CTkFont(size=14, weight="bold"))
        lang_label.pack(pady=15)
        lang_var = tk.StringVar(value="es - Spanish")
        lang_combo = ctk.CTkComboBox(
            dialog,
            values=[f"{code} - {name}" for code, name in self.languages.items()],
            variable=lang_var,
            width=350,
            height=40
        )
        lang_combo.pack(pady=10)
        
        # Buttons
        button_frame = ctk.CTkFrame(dialog)
        button_frame.pack(pady=20)
        
        def add_listener():
            name = name_entry.get().strip()
            language_selection = lang_var.get()
            language = language_selection.split(" - ")[0]  # Extract code
            
            if not name:
                messagebox.showerror("Error", "Listener name is required")
                return
            
            # Add to database
            profile_id = self.current_profile['id'] if not self.is_guest else None
            listener_id = self.db.add_listener(profile_id, name, language)
            
            # Add to current listeners
            listener = {
                'id': listener_id,
                'name': name,
                'language': language,
                'profile_id': profile_id
            }
            self.current_listeners.append(listener)
            
            dialog.destroy()
            self._refresh_listeners_display()
            self._update_translation_interface()
        
        save_btn = ctk.CTkButton(
            button_frame, 
            text="➕ Add Listener", 
            command=add_listener,
            width=150,
            height=40
        )
        save_btn.pack(side="left", padx=10)
        
        cancel_btn = ctk.CTkButton(
            button_frame, 
            text="❌ Cancel", 
            command=dialog.destroy,
            width=120,
            height=40
        )
        cancel_btn.pack(side="left", padx=10)
    
    def _load_profile_listeners(self):
        """Load listeners for current profile"""
        if self.current_profile:
            self.current_listeners = self.db.get_listeners(self.current_profile['id'])
            self._refresh_listeners_display()
    
    def _refresh_listeners_display(self):
        """Refresh the listeners display"""
        # Clear current display
        for widget in self.listeners_frame.winfo_children():
            widget.destroy()
        
        if not self.current_listeners:
            no_listeners_label = ctk.CTkLabel(
                self.listeners_frame,
                text="No listeners added yet.\nAdd listeners to enable translation.",
                font=ctk.CTkFont(size=12)
            )
            no_listeners_label.pack(pady=20)
            return
        
        # Add listeners
        for listener in self.current_listeners:
            listener_frame = ctk.CTkFrame(self.listeners_frame)
            listener_frame.pack(fill="x", pady=3, padx=5)
            
            listener_info = ctk.CTkLabel(
                listener_frame,
                text=f"👤 {listener['name']}\n({self.languages.get(listener['language'])})",
                font=ctk.CTkFont(size=11),
                justify="left"
            )
            listener_info.pack(side="left", padx=10, pady=8)
            
            delete_btn = ctk.CTkButton(
                listener_frame,
                text="❌",
                width=35,
                height=30,
                fg_color="red",
                command=lambda l=listener: self._delete_listener(l)
            )
            delete_btn.pack(side="right", padx=8, pady=5)
    
    def _delete_listener(self, listener: Dict):
        """Delete a listener"""
        if messagebox.askyesno("Confirm Delete", f"Remove listener '{listener['name']}'?"):
            self.db.delete_listener(listener['id'])
            self.current_listeners = [l for l in self.current_listeners if l['id'] != listener['id']]
            self._refresh_listeners_display()
            self._update_translation_interface()
    
    def _update_translation_interface(self):
        """Update translation interface state"""
        # Enable/disable start button based on listeners and AI readiness
        has_listeners = len(self.current_listeners) > 0
        ai_ready = self.ai_ready
        audio_ready = AUDIO_AVAILABLE
        
        if not audio_ready:
            self.start_btn.configure(state="disabled", text="❌ AUDIO NOT AVAILABLE")
            self.recording_status.configure(text="❌ Audio recording not available")
        elif not ai_ready:
            self.start_btn.configure(state="disabled", text="⏳ AI LOADING...")
            self.recording_status.configure(text="⏳ AI components loading...")
        elif not has_listeners:
            self.start_btn.configure(state="disabled", text="⚠️ ADD LISTENERS FIRST")
            self.recording_status.configure(text="⚠️ Add listeners to enable translation")
        else:
            if self.is_recording:
                self.start_btn.configure(state="normal", text="🛑 STOP SPEAKING", fg_color="red")
                self.recording_status.configure(text="🔴 Recording... Speak now!", text_color="red")
            else:
                self.start_btn.configure(state="normal", text="🎤 START SPEAKING", fg_color="green")
                self.recording_status.configure(text="✅ Ready to record", text_color="green")
    
    def _toggle_recording(self):
        """Toggle between start and stop recording"""
        if self.is_recording:
            self._stop_recording()
        else:
            self._start_recording()
    
    def _start_recording(self):
        """Start live recording"""
        if not AUDIO_AVAILABLE:
            messagebox.showerror("Audio Error", "Audio recording not available")
            return
        
        if not self.ai_ready:
            messagebox.showerror("AI Not Ready", "AI components are still loading")
            return
        
        if not self.current_listeners:
            messagebox.showerror("No Listeners", "Please add listeners before recording")
            return
        
        try:
            self.audio_recorder.start_recording()
            self.is_recording = True
            self._update_translation_interface()
            
            # Clear previous results
            self._clear_results()
            
        except Exception as e:
            messagebox.showerror("Recording Error", f"Failed to start recording: {e}")
    
    def _stop_recording(self):
        """Stop recording and process audio"""
        if not self.is_recording:
            return
        
        try:
            # Stop recording and get audio file
            audio_file = self.audio_recorder.stop_recording()
            self.is_recording = False
            self._update_translation_interface()
            
            if not audio_file:
                messagebox.showwarning("No Audio", "No audio was recorded")
                return
            
            # Process audio in background
            self.recording_status.configure(text="🔄 Processing speech...", text_color="orange")
            
            def process_audio():
                try:
                    self._process_recorded_audio(audio_file)
                except Exception as e:
                    messagebox.showerror("Processing Error", f"Failed to process speech: {e}")
                finally:
                    self.root.after(0, lambda: self.recording_status.configure(
                        text="✅ Ready to record", text_color="green"
                    ))
            
            threading.Thread(target=process_audio, daemon=True).start()
            
        except Exception as e:
            self.is_recording = False
            self._update_translation_interface()
            messagebox.showerror("Recording Error", f"Failed to stop recording: {e}")
    
    def _clear_results(self):
        """Clear previous results"""
        self.original_text_label.configure(text="🔄 Listening...")
        self.emotion_result_label.configure(text="🔄 Analyzing emotions...")
        
        # Clear cloned voices
        for widget in self.cloned_voices_frame.winfo_children():
            widget.destroy()
    
    def _process_recorded_audio(self, audio_file: str):
        """Process the recorded audio file"""
        try:
            # Step 1: Speech-to-Text
            self.root.after(0, lambda: self.original_text_label.configure(text="🔄 Converting speech to text..."))
            
            segments, info = self.whisper_model.transcribe(audio_file, beam_size=5)
            transcribed_text = " ".join([segment.text for segment in segments]).strip()
            original_language = info.language
            
            if not transcribed_text:
                self.root.after(0, lambda: self.original_text_label.configure(text="⚠️ No speech detected"))
                return
            
            self.root.after(0, lambda: self.original_text_label.configure(
                text=f"📝 \"{transcribed_text}\"\n🌍 Language: {self.languages.get(original_language, original_language)}"
            ))
            
            # Step 2: Emotion Analysis
            self.root.after(0, lambda: self.emotion_result_label.configure(text="🔄 Analyzing emotions..."))
            
            emotion_result = self.emotion_agent.analyze_text_emotion(transcribed_text)
            emotion_text = f"🎭 {emotion_result['primary_emotion'].title()} (confidence: {emotion_result['confidence']:.2f})"
            
            self.root.after(0, lambda: self.emotion_result_label.configure(text=emotion_text))
            
            # Step 3: Translation and Voice Cloning
            self._process_translations_live(transcribed_text, original_language, emotion_result)
            
        except Exception as e:
            print(f"❌ Audio processing error: {e}")
            self.root.after(0, lambda: self.original_text_label.configure(
                text=f"❌ Error processing speech: {e}"
            ))
    
    def _process_translations_live(self, text: str, original_lang: str, emotion_result: Dict):
        """Process translations and voice cloning for live system"""
        # Create output directory
        output_dir = "../data/audio/live_results"
        os.makedirs(output_dir, exist_ok=True)
        
        # Process each listener
        for i, listener in enumerate(self.current_listeners):
            try:
                target_lang = listener['language']
                listener_name = listener['name']
                
                # Skip if same language
                if target_lang == original_lang:
                    self.root.after(0, lambda l=listener: self._add_cloned_voice_result(
                        l, text, None, "Same language as original"
                    ))
                    continue
                
                # Update status
                status_text = f"🔄 Translating for {listener_name}..."
                self.root.after(0, lambda l=listener, s=status_text: self._add_cloned_voice_status(l, s))
                
                # Translation
                translation_config = {
                    "models_path": "../models/translation/marian_models",
                    "supported_pairs": [f"{original_lang}-{target_lang}"]
                }
                
                translator = TranslationAgent(translation_config)
                result = translator.translate_with_emotion(text, original_lang, target_lang, emotion_result)
                translated_text = result['translated_text']
                
                # Update status for voice cloning
                status_text = f"🎤 Cloning voice for {listener_name}..."
                self.root.after(0, lambda l=listener, s=status_text: self._update_cloned_voice_status(l, s))
                
                # Voice Cloning
                voice_result = self.voice_agent.clone_voice_with_emotion(
                    translated_text,
                    target_lang,
                    'ReferenceVoice',
                    emotion_result
                )
                
                if voice_result.get('success', True) and 'audio_data' in voice_result:
                    # Save audio file
                    emotion_name = emotion_result['primary_emotion']
                    timestamp = int(time.time())
                    filename = f"live_{listener_name}_{target_lang}_{emotion_name}_{timestamp}.wav"
                    filepath = os.path.join(output_dir, filename)
                    
                    with open(filepath, 'wb') as f:
                        f.write(voice_result['audio_data'])
                    
                    # Update UI with result
                    self.root.after(0, lambda l=listener, t=translated_text, f=filepath: 
                                   self._add_cloned_voice_result(l, t, f))
                else:
                    # Show error
                    error_msg = voice_result.get('error', 'Unknown error')
                    self.root.after(0, lambda l=listener, e=error_msg: 
                                   self._add_cloned_voice_result(l, translated_text, None, e))
                
            except Exception as e:
                print(f"❌ Translation error for {listener['name']}: {e}")
                self.root.after(0, lambda l=listener, e=str(e): 
                               self._add_cloned_voice_result(l, "Translation failed", None, e))
    
    def _add_cloned_voice_status(self, listener: Dict, status: str):
        """Add status message for voice cloning"""
        status_frame = ctk.CTkFrame(self.cloned_voices_frame)
        status_frame.pack(fill="x", pady=2, padx=5)
        
        status_label = ctk.CTkLabel(
            status_frame, 
            text=f"{listener['name']}: {status}",
            font=ctk.CTkFont(size=11)
        )
        status_label.pack(pady=8)
    
    def _update_cloned_voice_status(self, listener: Dict, status: str):
        """Update existing status (simplified - just add new status)"""
        self._add_cloned_voice_status(listener, status)
    
    def _add_cloned_voice_result(self, listener: Dict, translated_text: str, audio_file: Optional[str], error: str = None):
        """Add voice cloning result"""
        result_frame = ctk.CTkFrame(self.cloned_voices_frame)
        result_frame.pack(fill="x", pady=3, padx=5)
        
        # Listener info
        info_label = ctk.CTkLabel(
            result_frame,
            text=f"👤 {listener['name']} ({self.languages.get(listener['language'])})",
            font=ctk.CTkFont(size=12, weight="bold")
        )
        info_label.pack(anchor="w", padx=10, pady=5)
        
        # Translated text or error
        if error:
            text_label = ctk.CTkLabel(
                result_frame,
                text=f"❌ Error: {error}",
                font=ctk.CTkFont(size=10),
                text_color="red",
                wraplength=350
            )
        else:
            text_label = ctk.CTkLabel(
                result_frame,
                text=f"📝 {translated_text}",
                font=ctk.CTkFont(size=10),
                wraplength=350
            )
        text_label.pack(anchor="w", padx=10, pady=2)
        
        # Play button (if audio available)
        if audio_file and os.path.exists(audio_file):
            play_btn = ctk.CTkButton(
                result_frame,
                text="▶️ Play Voice",
                width=100,
                height=30,
                command=lambda: self._play_audio(audio_file)
            )
            play_btn.pack(anchor="w", padx=10, pady=5)
        elif not error:
            status_label = ctk.CTkLabel(
                result_frame,
                text="⚠️ Audio not available",
                font=ctk.CTkFont(size=9),
                text_color="orange"
            )
            status_label.pack(anchor="w", padx=10, pady=2)
    
    def _play_audio(self, audio_file: str):
        """Play audio file"""
        try:
            # Use system audio player
            if os.name == 'nt':  # Windows
                os.system(f'start {audio_file}')
            elif os.name == 'posix':  # Linux/Mac
                os.system(f'mpv "{audio_file}" >/dev/null 2>&1 &')
            else:
                messagebox.showinfo("Playback", f"Audio saved at: {audio_file}")
        except Exception as e:
            messagebox.showerror("Playback Error", f"Failed to play audio: {e}")
    
    def run(self):
        """Run the GUI application"""
        try:
            self.root.mainloop()
        except KeyboardInterrupt:
            print("Shutting down...")
        finally:
            # Cleanup
            if hasattr(self, 'audio_recorder') and self.audio_recorder.is_recording:
                self.audio_recorder.stop_recording()

if __name__ == "__main__":
    app = UETranslatorGUI()
    app.run()
