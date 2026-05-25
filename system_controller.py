import time
import ctypes
import screen_brightness_control as sbc
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

class SystemController:
    """
    Controls Windows master volume and screen brightness natively
    with throttling mechanisms for CPU efficiency and system smoothness.
    """
    def __init__(self, update_interval=0.1, change_threshold=0.03):
        self.update_interval = update_interval  # minimum 100ms interval
        self.change_threshold = change_threshold  # minimum 3% change
        
        # Initialize PyCaw for Windows Volume control
        try:
            self.devices = AudioUtilities.GetSpeakers()
            self.volume_interface = self.devices.EndpointVolume
            self.current_volume = self.volume_interface.GetMasterVolumeLevelScalar()
        except Exception as e:
            print(f"Warning: Failed to initialize PyCaw ({e}). Volume control disabled.")
            self.volume_interface = None
            self.current_volume = 0.5
            
        # Initialize Screen Brightness control
        try:
            # Get current brightness
            brightness_list = sbc.get_brightness()
            self.current_brightness = (brightness_list[0] / 100.0) if brightness_list else 0.5
        except Exception as e:
            print(f"Warning: Failed to initialize Screen Brightness ({e}). Brightness control disabled.")
            self.current_brightness = 0.5
            
        # Throttling timers
        self.last_volume_time = 0
        self.last_brightness_time = 0
        self.last_osd_time = 0

    def set_volume(self, value, force=False):
        """
        Sets Windows master volume (input value: 0.0 to 1.0).
        """
        if not self.volume_interface:
            return
            
        now = time.time()
        # Check throttling timers & change threshold (unless forced)
        if force or (now - self.last_volume_time > self.update_interval) or (abs(value - self.current_volume) > self.change_threshold):
            # Clamp value in range 0.0 - 1.0
            value = max(0.0, min(1.0, value))
            
            try:
                self.volume_interface.SetMasterVolumeLevelScalar(value, None)
                self.current_volume = value
                self.last_volume_time = now
                
                # Trigger Windows OSD (rapid Volume Up + Down keypresses) to show the default volume HUD
                if force or (now - self.last_osd_time > 0.3):
                    ctypes.windll.user32.keybd_event(0xAF, 0, 0, 0)
                    ctypes.windll.user32.keybd_event(0xAF, 0, 2, 0)
                    ctypes.windll.user32.keybd_event(0xAE, 0, 0, 0)
                    ctypes.windll.user32.keybd_event(0xAE, 0, 2, 0)
                    self.last_osd_time = now
            except Exception as e:
                print(f"Error setting volume: {e}")

    def set_brightness(self, value, force=False):
        """
        Sets Windows screen brightness (input value: 0.0 to 1.0).
        """
        now = time.time()
        # Check throttling timers & change threshold (unless forced)
        if force or (now - self.last_brightness_time > self.update_interval) or (abs(value - self.current_brightness) > self.change_threshold):
            # Clamp value in range 0.0 - 1.0
            value = max(0.0, min(1.0, value))
            brightness_percentage = int(value * 100)
            
            try:
                sbc.set_brightness(brightness_percentage)
                self.current_brightness = value
                self.last_brightness_time = now
            except Exception as e:
                # Log error occasionally to prevent spamming the console
                pass
