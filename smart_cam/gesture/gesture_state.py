from enum import Enum

class Gesture(Enum):
    NONE = "None"
    OPEN_PALM = "Open Palm (Next Scene)"
    FIST = "Fist (Toggle Mic)"
    ONE_FINGER = "One Finger (Zoom In)"
    TWO_FINGERS = "Two Fingers (Zoom Out)"
    SWIPE_LEFT = "Swipe Left"
    SWIPE_RIGHT = "Swipe Right"
