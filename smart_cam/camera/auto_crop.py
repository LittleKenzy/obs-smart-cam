import cv2
import numpy as np
from smart_cam.config.config import config_loader

class AutoCrop:
    def __init__(self):
        self.enabled = config_loader.get("auto_crop.enabled", True)
        self.smooth_factor = config_loader.get("auto_crop.smooth_factor", 0.1)
        self.zoom_level = config_loader.get("auto_crop.zoom_level", 1.5)
        self.face_padding = config_loader.get("auto_crop.face_padding", 50)
        
        self.current_center_x = None
        self.current_center_y = None
        self.out_width = None
        self.out_height = None

    def process(self, frame, landmarks=None):
        if not self.enabled:
            return frame

        height, width, _ = frame.shape
        
        # Calculate target output size based on zoom level
        if self.out_width is None:
            self.out_width = int(width / self.zoom_level)
            self.out_height = int(height / self.zoom_level)

        target_x, target_y = width // 2, height // 2

        # If landmarks are detected, use them to center
        # Mediapipe hands returns normalized coordinates [0, 1]
        if landmarks:
            # Simple average of all landmarks
            x_coords = [lm.x for lm in landmarks.landmark]
            y_coords = [lm.y for lm in landmarks.landmark]
            
            if x_coords and y_coords:
                avg_x = sum(x_coords) / len(x_coords)
                avg_y = sum(y_coords) / len(y_coords)
                
                target_x = int(avg_x * width)
                target_y = int(avg_y * height)
        
        # Initialize current center if first frame
        if self.current_center_x is None:
            self.current_center_x = target_x
            self.current_center_y = target_y

        # Smooth transition
        self.current_center_x += (target_x - self.current_center_x) * self.smooth_factor
        self.current_center_y += (target_y - self.current_center_y) * self.smooth_factor

        # Calculate crop coordinates (top-left)
        x1 = int(self.current_center_x - self.out_width // 2)
        y1 = int(self.current_center_y - self.out_height // 2)

        # Clamp to frame boundaries
        x1 = max(0, min(x1, width - self.out_width))
        y1 = max(0, min(y1, height - self.out_height))
        
        x2 = x1 + self.out_width
        y2 = y1 + self.out_height

        cropped = frame[y1:y2, x1:x2]
        
        # Resize back to original size for display/OBS
        return cv2.resize(cropped, (width, height))
