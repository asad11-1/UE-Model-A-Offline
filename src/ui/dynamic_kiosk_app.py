"""
Universal Emotional Translator - Dynamic Kiosk Application
Completely dynamic user profile management
"""
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import json
import os
import sys
from pathlib import Path
from datetime import datetime

# Add src to path
sys.path.append(str(Path(__file__).parent.parent))

from ue_main_controller import UEMainController

class DynamicUEKioskApp:
    """Dynamic kiosk application with user-managed profiles"""
    
    def __init__(self):
        self.config_path = "/home/ubuntu/UE_Model_A_Offline/src/config.json"
        self.profiles_path = "/home/ubuntu/UE_Model_A_Offline/data/user_profiles.json"
        self.ue_controller = None
        self.is_translating = False
        self.current_profile = None
        
        # Ensure data directory exists
        os.makedirs(os.path.dirname(self.profiles_path), exist_ok=True)
        
        # Load configuration and profiles
        self._load_config()
        self._load_user_profiles()
        
        # Initialize GUI
        self._create_main_window()
        self._show_user_selection()
        
        print("🖥️ Dynamic UE Kiosk Application initialized")
    
    def _load_config(self):
        """Load system configuration"""
        with open(self.config_path, 'r') as f:
            self.config = json.load(f)
    
    def _load_user_profiles(self):
        """Load user profiles from file"""
        if os.path.exists(self.profiles_path):
            with open(self.profiles_path, 'r') as f:
                self.user_profiles = json.load(f)
        else:
            # Create default empty profiles structure
            self.user_profiles = {
                "profiles": [],
                "last_updated": datetime.now().isoformat()
            }
            self._save_user_profiles()
    
    def _save_user_profiles(self):
        """Save user profiles to file"""
        self.user_profiles["last_updated"] = datetime.now().isoformat()
        with open(self.profiles_path, 'w') as f:
            json.dump(self.user_profiles, f, indent=2)
    
    def _create_main_window(self):
        """Create main window"""
        self.root = tk.Tk()
        self.root.title("Universal Emotional Translator - Model A Offline")
        
        # Responsive window size
        self.root.geometry("1000x700")
        self.root.configure(bg='#1a1a1a')
        
        # Key bindings
        self.root.bind('<Escape>', self._emergency_exit)
        self.root.bind('<F11>', self._toggle_fullscreen)
        
        # Configure styles
        self._setup_styles()
    
    def _setup_styles(self):
        """Setup UI styles"""
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        self.style.configure('Large.TButton', font=('Arial', 16, 'bold'), padding=(20, 15))
        self.style.configure('Header.TLabel', font=('Arial', 24, 'bold'), background='#1a1a1a', foreground='#ffffff')
    
    def _show_user_selection(self):
        """Show dynamic user profile selection"""
        self._clear_window()
        
        # Main container
        main_frame = tk.Frame(self.root, bg='#1a1a1a')
        main_frame.pack(fill='both', expand=True, padx=30, pady=30)
        
        # Header
        header_frame = tk.Frame(main_frame, bg='#1a1a1a')
        header_frame.pack(fill='x', pady=(0, 30))
        
        title_label = tk.Label(header_frame,
                              text="🎯 Universal Emotional Translator",
                              font=('Arial', 28, 'bold'),
                              bg='#1a1a1a', fg='#ffffff')
        title_label.pack()
        
        subtitle_label = tk.Label(header_frame,
                                 text="Select User Profile or Create New Profile",
                                 font=('Arial', 14),
                                 bg='#1a1a1a', fg='#cccccc')
        subtitle_label.pack(pady=(5, 0))
        
        # Profiles section
        profiles_frame = tk.Frame(main_frame, bg='#1a1a1a')
        profiles_frame.pack(fill='both', expand=True)
        
        # Existing profiles
        if self.user_profiles["profiles"]:
            profiles_label = tk.Label(profiles_frame,
                                     text="👤 EXISTING PROFILES",
                                     font=('Arial', 18, 'bold'),
                                     bg='#1a1a1a', fg='#ffffff')
            profiles_label.pack(pady=(0, 20))
            
            # Scrollable frame for profiles
            profiles_canvas = tk.Canvas(profiles_frame, bg='#1a1a1a', height=200)
            profiles_scrollbar = ttk.Scrollbar(profiles_frame, orient="vertical", command=profiles_canvas.yview)
            scrollable_frame = tk.Frame(profiles_canvas, bg='#1a1a1a')
            
            scrollable_frame.bind(
                "<Configure>",
                lambda e: profiles_canvas.configure(scrollregion=profiles_canvas.bbox("all"))
            )
            
            profiles_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            profiles_canvas.configure(yscrollcommand=profiles_scrollbar.set)
            
            # Add existing profiles
            for i, profile in enumerate(self.user_profiles["profiles"]):
                self._create_profile_widget(scrollable_frame, profile, i)
            
            profiles_canvas.pack(side="left", fill="both", expand=True)
            profiles_scrollbar.pack(side="right", fill="y")
        else:
            no_profiles_label = tk.Label(profiles_frame,
                                        text="No profiles found. Create your first profile below.",
                                        font=('Arial', 14),
                                        bg='#1a1a1a', fg='#cccccc')
            no_profiles_label.pack(pady=20)
        
        # Action buttons
        actions_frame = tk.Frame(main_frame, bg='#1a1a1a')
        actions_frame.pack(fill='x', pady=(30, 0))
        
        # Create new profile button
        new_profile_btn = tk.Button(actions_frame,
                                   text="➕ CREATE NEW PROFILE",
                                   font=('Arial', 16, 'bold'),
                                   width=20, height=2,
                                   bg='#009900', fg='white',
                                   relief='raised', bd=3,
                                   command=self._create_new_profile)
        new_profile_btn.pack(side='left', padx=(0, 10))
        
        # Guest mode button
        guest_btn = tk.Button(actions_frame,
                             text="🌐 GUEST MODE",
                             font=('Arial', 16, 'bold'),
                             width=15, height=2,
                             bg='#666600', fg='white',
                             relief='raised', bd=3,
                             command=self._start_guest_mode)
        guest_btn.pack(side='left', padx=10)
        
        # Admin button
        admin_btn = tk.Button(actions_frame,
                             text="⚙️ ADMIN",
                             font=('Arial', 16, 'bold'),
                             width=10, height=2,
                             bg='#cc6600', fg='white',
                             relief='raised', bd=3,
                             command=self._admin_panel)
        admin_btn.pack(side='right')
        
        # Status
        status_label = tk.Label(main_frame,
                               text=f"🟢 System Ready | Profiles: {len(self.user_profiles['profiles'])} | {datetime.now().strftime('%H:%M:%S')}",
                               font=('Arial', 10),
                               bg='#1a1a1a', fg='#00ff00')
        status_label.pack(side='bottom', pady=(20, 0))
    
    def _create_profile_widget(self, parent, profile, index):
        """Create widget for existing profile"""
        profile_frame = tk.Frame(parent, bg='#2a2a2a', relief='raised', bd=2)
        profile_frame.pack(fill='x', pady=5, padx=5)
        
        # Profile info
        info_frame = tk.Frame(profile_frame, bg='#2a2a2a')
        info_frame.pack(side='left', fill='both', expand=True, padx=15, pady=10)
        
        name_label = tk.Label(info_frame,
                             text=f"👤 {profile['name']}",
                             font=('Arial', 14, 'bold'),
                             bg='#2a2a2a', fg='white')
        name_label.pack(anchor='w')
        
        lang_label = tk.Label(info_frame,
                             text=f"🌍 {profile['source_language'].upper()} → {profile['target_language'].upper()}",
                             font=('Arial', 12),
                             bg='#2a2a2a', fg='#cccccc')
        lang_label.pack(anchor='w')
        
        if 'description' in profile and profile['description']:
            desc_label = tk.Label(info_frame,
                                 text=f"📝 {profile['description']}",
                                 font=('Arial', 10),
                                 bg='#2a2a2a', fg='#999999')
            desc_label.pack(anchor='w')
        
        # Action buttons
        buttons_frame = tk.Frame(profile_frame, bg='#2a2a2a')
        buttons_frame.pack(side='right', padx=10, pady=10)
        
        select_btn = tk.Button(buttons_frame,
                              text="SELECT",
                              font=('Arial', 12, 'bold'),
                              width=8, height=1,
                              bg='#0066cc', fg='white',
                              command=lambda: self._select_profile(profile))
        select_btn.pack(pady=2)
        
        edit_btn = tk.Button(buttons_frame,
                            text="EDIT",
                            font=('Arial', 10),
                            width=8, height=1,
                            bg='#cc9900', fg='white',
                            command=lambda: self._edit_profile(index))
        edit_btn.pack(pady=2)
        
        delete_btn = tk.Button(buttons_frame,
                              text="DELETE",
                              font=('Arial', 10),
                              width=8, height=1,
                              bg='#cc3300', fg='white',
                              command=lambda: self._delete_profile(index))
        delete_btn.pack(pady=2)
    
    def _create_new_profile(self):
        """Create new user profile dialog"""
        profile_dialog = tk.Toplevel(self.root)
        profile_dialog.title("Create New Profile")
        profile_dialog.geometry("500x400")
        profile_dialog.configure(bg='#2a2a2a')
        profile_dialog.transient(self.root)
        profile_dialog.grab_set()
        
        # Center the dialog
        profile_dialog.geometry("+%d+%d" % (self.root.winfo_rootx() + 250, self.root.winfo_rooty() + 150))
        
        # Form fields
        fields_frame = tk.Frame(profile_dialog, bg='#2a2a2a')
        fields_frame.pack(fill='both', expand=True, padx=30, pady=30)
        
        # Name field
        tk.Label(fields_frame, text="👤 Profile Name:", font=('Arial', 12, 'bold'), bg='#2a2a2a', fg='white').pack(anchor='w')
        name_entry = tk.Entry(fields_frame, font=('Arial', 12), width=30)
        name_entry.pack(fill='x', pady=(5, 15))
        
        # Source language
        tk.Label(fields_frame, text="🗣️ Source Language (You speak):", font=('Arial', 12, 'bold'), bg='#2a2a2a', fg='white').pack(anchor='w')
        source_var = tk.StringVar(value="en")
        source_combo = ttk.Combobox(fields_frame, textvariable=source_var, font=('Arial', 12), width=27)
        source_combo['values'] = ('en', 'es', 'fr', 'ar', 'de', 'zh', 'ja', 'ru')
        source_combo.pack(fill='x', pady=(5, 15))
        
        # Target language
        tk.Label(fields_frame, text="🌍 Target Language (You want to hear):", font=('Arial', 12, 'bold'), bg='#2a2a2a', fg='white').pack(anchor='w')
        target_var = tk.StringVar(value="es")
        target_combo = ttk.Combobox(fields_frame, textvariable=target_var, font=('Arial', 12), width=27)
        target_combo['values'] = ('en', 'es', 'fr', 'ar', 'de', 'zh', 'ja', 'ru')
        target_combo.pack(fill='x', pady=(5, 15))
        
        # Description field
        tk.Label(fields_frame, text="📝 Description (Optional):", font=('Arial', 12, 'bold'), bg='#2a2a2a', fg='white').pack(anchor='w')
        desc_entry = tk.Entry(fields_frame, font=('Arial', 12), width=30)
        desc_entry.pack(fill='x', pady=(5, 15))
        
        # Buttons
        buttons_frame = tk.Frame(fields_frame, bg='#2a2a2a')
        buttons_frame.pack(fill='x', pady=(20, 0))
        
        def save_profile():
            name = name_entry.get().strip()
            source = source_var.get()
            target = target_var.get()
            description = desc_entry.get().strip()
            
            if not name:
                messagebox.showerror("Error", "Profile name is required!")
                return
            
            if source == target:
                messagebox.showerror("Error", "Source and target languages must be different!")
                return
            
            # Create new profile
            new_profile = {
                "name": name,
                "source_language": source,
                "target_language": target,
                "description": description,
                "created_date": datetime.now().isoformat(),
                "voice_cloning": True,
                "emotion_preservation": True
            }
            
            # Add to profiles
            self.user_profiles["profiles"].append(new_profile)
            self._save_user_profiles()
            
            profile_dialog.destroy()
            self._show_user_selection()  # Refresh the screen
            
            messagebox.showinfo("Success", f"Profile '{name}' created successfully!")
        
        save_btn = tk.Button(buttons_frame, text="💾 SAVE PROFILE", font=('Arial', 12, 'bold'),
                           bg='#009900', fg='white', command=save_profile)
        save_btn.pack(side='left')
        
        cancel_btn = tk.Button(buttons_frame, text="❌ CANCEL", font=('Arial', 12, 'bold'),
                             bg='#cc3300', fg='white', command=profile_dialog.destroy)
        cancel_btn.pack(side='right')
        
        # Focus on name entry
        name_entry.focus()
    
    def _edit_profile(self, index):
        """Edit existing profile"""
        profile = self.user_profiles["profiles"][index]
        
        # Similar dialog to create_new_profile but pre-filled
        # Implementation similar to _create_new_profile...
        messagebox.showinfo("Edit Profile", f"Edit functionality for {profile['name']} - Implementation needed")
    
    def _delete_profile(self, index):
        """Delete profile with confirmation"""
        profile = self.user_profiles["profiles"][index]
        
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete profile '{profile['name']}'?"):
            del self.user_profiles["profiles"][index]
            self._save_user_profiles()
            self._show_user_selection()  # Refresh
            messagebox.showinfo("Deleted", f"Profile '{profile['name']}' has been deleted.")
    
    def _select_profile(self, profile):
        """Select profile and start translation"""
        self.current_profile = profile
        print(f"👤 Selected profile: {profile['name']}")
        
        # Update main config
        self.config['user_profiles']['default_profile'] = profile
        with open(self.config_path, 'w') as f:
            json.dump(self.config, f, indent=2)
        
        self._show_translation_interface()
    
    def _start_guest_mode(self):
        """Start guest mode with quick setup"""
        guest_profile = {
            "name": "Guest User",
            "source_language": "en",
            "target_language": "es",
            "description": "Temporary guest access",
            "voice_cloning": True,
            "emotion_preservation": True
        }
        self._select_profile(guest_profile)
    
    def _show_translation_interface(self):
        """Show main translation interface"""
        self._clear_window()
        
        # Implementation of translation interface...
        # (This would be the real-time translation UI)
        
        main_frame = tk.Frame(self.root, bg='#1a1a1a')
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Header
        header_text = f"🎯 UE Translator | User: {self.current_profile['name']} | {self.current_profile['source_language'].upper()} → {self.current_profile['target_language'].upper()}"
        header_label = tk.Label(main_frame, text=header_text,
                               font=('Arial', 16, 'bold'),
                               bg='#2a2a2a', fg='white', pady=15)
        header_label.pack(fill='x')
        
        # Status
        self.status_label = tk.Label(main_frame,
                                    text="🎤 READY TO TRANSLATE - Say something!",
                                    font=('Arial', 18, 'bold'),
                                    bg='#1a1a1a', fg='#00ff00')
        self.status_label.pack(pady=20)
        
        # Start translation button
        start_btn = tk.Button(main_frame,
                             text="🎤 START TRANSLATION",
                             font=('Arial', 20, 'bold'),
                             width=20, height=3,
                             bg='#009900', fg='white',
                             relief='raised', bd=5,
                             command=self._start_translation)
        start_btn.pack(pady=20)
        
        # Back button
        back_btn = tk.Button(main_frame,
                           text="👤 CHANGE USER",
                           font=('Arial', 12, 'bold'),
                           bg='#666666', fg='white',
                           command=self._show_user_selection)
        back_btn.pack(pady=10)
    
    def _start_translation(self):
        """Start real-time translation"""
        try:
            # Initialize UE controller
            self.ue_controller = UEMainController(self.config_path)
            
            # Update status
            self.status_label.config(text="🔴 LISTENING... Speak now!", fg='#ff6666')
            
            messagebox.showinfo("Translation Started", 
                               f"Real-time translation active for {self.current_profile['name']}\n" +
                               f"Speaking in {self.current_profile['source_language'].upper()}, " +
                               f"translating to {self.current_profile['target_language'].upper()}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to start translation: {e}")
    
    def _admin_panel(self):
        """Show admin panel"""
        messagebox.showinfo("Admin Panel", "Admin panel - Implementation for system settings")
    
    def _clear_window(self):
        """Clear all widgets from window"""
        for widget in self.root.winfo_children():
            widget.destroy()
    
    def _emergency_exit(self, event=None):
        """Emergency exit (Escape key)"""
        if messagebox.askyesno("Exit", "Are you sure you want to exit the Universal Emotional Translator?"):
            if self.ue_controller:
                self.ue_controller.cleanup()
            self.root.quit()
    
    def _toggle_fullscreen(self, event=None):
        """Toggle fullscreen mode (F11)"""
        self.root.attributes('-fullscreen', not self.root.attributes('-fullscreen'))
    
    def run(self):
        """Run the application"""
        self.root.mainloop()

if __name__ == "__main__":
    app = DynamicUEKioskApp()
    app.run()
