from __future__ import annotations
import os
import time
import subprocess
import shutil
from threading import Thread
from PIL import Image
from ovos_workshop.skills import OVOSSkill
from ovos_workshop.decorators import intent_handler
from ovos_utils.process_utils import RuntimeRequirements
from ovos_utils import classproperty

class PhotoCountdownSkill(OVOSSkill):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Directory where the GUI client looks for images to display
        self.gui_assets_dir = os.path.expanduser("~/Downloads/ovos-mac-uv-latest/pyhtmx-gui-client/src/pyhtmx_gui/assets/images")
        os.makedirs(self.gui_assets_dir, exist_ok=True)
        
        # Path to the default macOS camera shutter sound
        self.shutter_sound = "/System/Library/Components/CoreAudio.component/Contents/SharedSupport/SystemSounds/system/Grab.aif"
        
        # Path to the overlay image included in the skill package
        self.overlay_path = os.path.join(os.path.dirname(__file__), "here.png")

    def _get_gui_url(self):
        # Generates a unique URL with a timestamp to bypass browser caching
        timestamp = int(time.time())
        return f"/assets/images/ovos_selfie.jpg?v={timestamp}"

    @intent_handler("take.photo.intent")
    def handle_take_photo(self, message):
        # Prepare the GUI for the countdown
        self.gui["title"] = "Selfie Mode"
        self.gui["text"] = "Get ready..."
        self.gui["img_url"] = "" 
        
        # Display the page (ensure photo-page.py exists in gui/py-htmx/)
        self.gui.show_page("photo-page", override_idle=60)
        Thread(target=self._run_camera_sequence, daemon=True).start()

    def _run_camera_sequence(self):
        temp_path = os.path.join(self.gui_assets_dir, "ovos_selfie.jpg")
        desktop_path = os.path.expanduser("~/Desktop/ovos_selfie_mac.jpg")
        
        # Clear previous session image if it exists
        if os.path.exists(temp_path):
            os.remove(temp_path)

        time.sleep(1.5)
        
        # Voice and visual countdown
        for i in range(3, 0, -1):
            self.speak(str(i))
            self.gui["text"] = str(i)
            time.sleep(1.5)

        self.gui["text"] = "Smile! 📸"
        self.speak("Smile!", wait=False)

        try:
            # 1. Capture the photo using imagesnap (cli tool)
            subprocess.run(["imagesnap", "-q", "-w", "0.5", temp_path], check=True)
            
            # 2. Play shutter sound
            if os.path.exists(self.shutter_sound):
                subprocess.run(["afplay", self.shutter_sound])

            # 3. Apply the 'here.png' overlay
            if os.path.exists(self.overlay_path):
                photo = Image.open(temp_path).convert("RGBA")
                overlay = Image.open(self.overlay_path).convert("RGBA")
                
                # Resize overlay to match the photo dimensions
                overlay = overlay.resize(photo.size, Image.Resampling.LANCZOS)
                
                # Composite the images
                combined = Image.alpha_composite(photo, overlay)
                
                # Save back as JPEG for the GUI
                combined.convert("RGB").save(temp_path, "JPEG")

            # 4. Save a copy to the Desktop for the user
            shutil.copy(temp_path, desktop_path)
            
            # Update GUI with the final result
            self.gui["img_url"] = self._get_gui_url()
            self.gui["title"] = "Looking good!"
            self.gui["text"] = "" 
            self.speak("Looking good!")
            
        except Exception as e:
            self.log.error(f"Error during selfie sequence: {e}")
            self.gui["text"] = "Error! ❌"
            self.speak("Something went wrong with the camera.")

    @classproperty
    def runtime_requirements(self):
        return RuntimeRequirements(gui_before_load=True)

    def stop(self):
        self.gui.release()