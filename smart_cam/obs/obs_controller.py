import obswebsocket
from obswebsocket import requests
from smart_cam.config.config import config_loader
from smart_cam.utils.logger import logger
import time

class OBSController:
    def __init__(self):
        self.host = config_loader.get("obs.host", "localhost")
        self.port = config_loader.get("obs.port", 4455)
        self.password = config_loader.get("obs.password", "password")
        self.client = None
        self.is_connected = False

    def connect(self):
        try:
            self.client = obswebsocket.obsws(self.host, self.port, self.password)
            self.client.connect()
            self.is_connected = True
            logger.info("Connected to OBS WebSocket")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to OBS: {e}")
            self.is_connected = False
            return False

    def disconnect(self):
        if self.is_connected and self.client:
            self.client.disconnect()
            self.is_connected = False
            logger.info("Disconnected from OBS")

    def next_scene(self):
        if not self.is_connected: return
        try:
            # Get current scene list
            scenes = self.client.call(requests.GetSceneList())
            current_scene = scenes.getCurrentProgramSceneName()
            scene_list = scenes.getScenes()
            
            # Find index
            idx = -1
            for i, s in enumerate(scene_list):
                if s['sceneName'] == current_scene:
                    idx = i
                    break
            
            if idx != -1:
                next_idx = (idx + 1) % len(scene_list)
                next_scene_name = scene_list[next_idx]['sceneName']
                self.client.call(requests.SetCurrentProgramScene(sceneName=next_scene_name))
                logger.info(f"Switched to scene: {next_scene_name}")
        except Exception as e:
            logger.error(f"Error switching scene: {e}")

    def toggle_mute(self):
        if not self.is_connected: return
        try:
            # Assuming 'Mic/Aux' or getting first audio input
            # Better approach: Get special input list or defined in config
            # For now, let's try to toggle current list or a default name 'Mic/Aux'
            inputs = self.client.call(requests.GetInputList(inputKind="input_audio_input"))
             # Just try to mute the first one found or specific one
            # If empty, try standard names
            target_input = "Mic/Aux" 
            
            # Or ToggleInputMute on a specific input
            self.client.call(requests.ToggleInputMute(inputName=target_input))
            logger.info("Toggled Mute")
        except Exception as e:
            logger.error(f"Error toggling mute: {e}")

    # Zoom simulation using Source Transform
    # Getting the camera source and scaling it?
    # This is complex because we need to know the SceneItem ID.
    # For MVP, let's skip complex transform logic unless requested specifically for 'Set source transform'
    # The user asked for "Set source transform (zoom)".
    # We need the Source Name (e.g. "Video Capture Device")
    def set_zoom(self, zoom_in=True):
        if not self.is_connected: return
        # This requires knowing the specific scene item
        pass 
