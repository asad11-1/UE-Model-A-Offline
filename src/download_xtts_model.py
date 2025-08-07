from TTS.api import TTS
import torch

# --- COMPREHENSIVE FIX FOR PYTORCH 2.6+ 'weights_only' SECURITY UPDATE ---
print("🔧 Applying comprehensive fix for PyTorch 2.6+ security update...")

# Import torch serialization module
import torch.serialization

# Import ALL the TTS classes that might be needed (with correct paths)
safe_classes = []

# Try to import each class individually and add to safe list
classes_to_import = [
    ("TTS.tts.configs.xtts_config", "XttsConfig"),
    ("TTS.tts.models.xtts", "XttsAudioConfig"),
    ("TTS.tts.models.xtts", "XttsArgs"),
    ("TTS.config.shared_configs", "BaseDatasetConfig"),
    ("TTS.config.shared_configs", "BaseAudioConfig"),
]

for module_name, class_name in classes_to_import:
    try:
        module = __import__(module_name, fromlist=[class_name])
        cls = getattr(module, class_name)
        safe_classes.append(cls)
        print(f"   ✅ Imported {module_name}.{class_name}")
    except (ImportError, AttributeError) as e:
        print(f"   ⚠️  Couldn't import {module_name}.{class_name}: {e}")

if safe_classes:
    torch.serialization.add_safe_globals(safe_classes)
    print(f"✅ Added {len(safe_classes)} TTS classes to PyTorch safe globals.")
else:
    print("⚠️  No TTS classes could be imported. Will try alternative approach...")

