import time
from collections import deque
from smart_cam.gesture.gesture_state import Gesture
from smart_cam.config.config import config_loader
from smart_cam.utils.logger import logger

class GestureDetector:
    def __init__(self):
        self.history = deque(maxlen=20)  # For tracking movement (swipes)
        self.gesture_buffer = deque(maxlen=config_loader.get("gesture.debounce_frames", 5))
        self.swipe_threshold = config_loader.get("gesture.swipe_threshold", 0.15)
        
        self.current_gesture = Gesture.NONE
        self.last_triggered_time = 0
        self.cooldown = 1.0  # seconds between triggers for same gesture

    def detect(self, landmarks):
        if not landmarks:
            self.history.clear()
            return Gesture.NONE

        fingers_up = self._count_fingers(landmarks)
        
        # Classification
        detected = Gesture.NONE
        
        # 1. Static Gestures
        if sum(fingers_up) == 5:
            detected = Gesture.OPEN_PALM
        elif sum(fingers_up) == 0:
            detected = Gesture.FIST
        elif fingers_up == [0, 1, 0, 0, 0]: # Thumb down, Index up, others down
            detected = Gesture.ONE_FINGER
        elif fingers_up == [0, 1, 1, 0, 0]:
            detected = Gesture.TWO_FINGERS

        # 2. Dynamic Gestures (Swipe) override static if movement is significant
        swipe = self._detect_swipe(landmarks)
        if swipe != Gesture.NONE:
            detected = swipe

        # 3. Debouncing
        self.gesture_buffer.append(detected)
        
        # Only return if buffer is full of same gesture
        if len(self.gesture_buffer) == self.gesture_buffer.maxlen:
            if all(g == detected for g in self.gesture_buffer):
                return detected
        
        return self.gesture_buffer[-1] if self.gesture_buffer else Gesture.NONE

    def _count_fingers(self, landmarks):
        # Tips ids: 4, 8, 12, 16, 20
        # PIP/MCP for reference
        
        lms = landmarks.landmark
        
        # Thumb: compare x (assuming right hand logic for now or relative to bounding box)
        # Actually simplest is to check if tip is to the left/right of IP depending on hand side.
        # But Mediapipe mirrors... let's use a simpler heuristic for extended fingers:
        # Distance from wrist(0) to tip > Distance from wrist(0) to PIP(joint).
        
        fingers = []
        
        # Thumb (4) - Logic depends on hand orientation.
        # Simple heuristic: Check if tip x is further from palm center than IP x.
        # For robustness, we'll verify this later. Let's start with standard Y-axis check for others.
        
        # For the 4 long fingers, check if Tip.y < Pip.y (screen coordinates, y increases downwards)
        # 8: Index, 12: Middle, 16: Ring, 20: Pinky
        tips = [8, 12, 16, 20]
        pips = [6, 10, 14, 18]
        
        # Pseudo-thumb check: calculate distance from wrist
        wrist = lms[0]
        thumb_tip = lms[4]
        thumb_ip = lms[3]
        
        # Vector comparison or simple distance check
        import math
        dist = lambda p1, p2: math.hypot(p1.x - p2.x, p1.y - p2.y)
        
        if dist(wrist, thumb_tip) > dist(wrist, thumb_ip) * 1.2: # Simple extension check
             fingers.append(1)
        else:
             fingers.append(0)

        for tip, pip in zip(tips, pips):
            if lms[tip].y < lms[pip].y:
                fingers.append(1)
            else:
                fingers.append(0)
                
        return fingers

    def _detect_swipe(self, landmarks):
        # Tracking wrist x position
        curr_x = landmarks.landmark[0].x
        self.history.append(curr_x)
        
        if len(self.history) < 5:
            return Gesture.NONE
            
        # Check movement over last N frames
        start_x = self.history[0]
        end_x = self.history[-1]
        diff = end_x - start_x
        
        if abs(diff) > self.swipe_threshold:
            if diff > 0: # Moving Right (for user facing camera, means swipe left logic usually?)
                 # Screen coordinates: 0 is left, 1 is right.
                 # x increases -> Moving right
                 return Gesture.SWIPE_RIGHT
            else:
                 return Gesture.SWIPE_LEFT
                 
        return Gesture.NONE
