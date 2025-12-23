import cv2
from smart_cam.config.config import config_loader
from smart_cam.utils.logger import logger

class CameraManager:
    def __init__(self):
        self.cap = None
        self.index = config_loader.get("camera.index", 0)
        self.width = config_loader.get("camera.width", 1280)
        self.height = config_loader.get("camera.height", 720)
        self.fps = config_loader.get("camera.fps", 30)
        self.flip = config_loader.get("camera.flip", True)

    def start(self):
        logger.info(f"Starting camera at index {self.index}")
        self.cap = cv2.VideoCapture(self.index)
        
        if not self.cap.isOpened():
            logger.error(f"Failed to open camera at index {self.index}")
            return False

        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        self.cap.set(cv2.CAP_PROP_FPS, self.fps)
        return True

    def read(self):
        if not self.cap or not self.cap.isOpened():
            return False, None
            
        ret, frame = self.cap.read()
        if ret and self.flip:
            frame = cv2.flip(frame, 1)
        return ret, frame

    def release(self):
        if self.cap:
            self.cap.release()
        logger.info("Camera released")

    def is_opened(self):
        return self.cap is not None and self.cap.isOpened()
