import cv2
import time
import sys
import numpy as np

from smart_cam.config.config import config_loader
from smart_cam.utils.logger import logger
from smart_cam.camera.camera_manager import CameraManager
from smart_cam.camera.auto_crop import AutoCrop
from smart_cam.gesture.hand_tracker import HandTracker
from smart_cam.gesture.gesture_detector import GestureDetector
from smart_cam.gesture.gesture_state import Gesture
from smart_cam.obs.obs_controller import OBSController

def main():
    logger.info("Initializing Smart Gesture Camera...")
    
    # 1. Initialize Modules
    camera = CameraManager()
    if not camera.start():
        return

    tracker = HandTracker()
    detector = GestureDetector()
    auto_crop = AutoCrop()
    obs = OBSController()
    
    # Try connecting to OBS (non-blocking or handled internally)
    obs.connect()

    logger.info("Starting Main Loop. Press 'q' to exit.")
    
    frame_count = 0
    start_time = time.time()
    fps = 0

    while camera.is_opened():
        ret, frame = camera.read()
        if not ret:
            logger.warning("Failed to read frame")
            break

        # 2. Process Hand Tracking
        results = tracker.process(frame)
        
        # 3. Detect Gesture
        current_gesture = Gesture.NONE
        landmarks = None
        
        if results.multi_hand_landmarks:
            # Use the first hand detected (or primary)
            landmarks = results.multi_hand_landmarks[0]
            current_gesture = detector.detect(landmarks)
            
            # Draw Skeleton
            frame = tracker.draw_landmarks(frame, results)

        # 4. Execute OBS Command
        if current_gesture != Gesture.NONE:
            # Add cooldown to prevent spamming from same gesture hold
            current_time = time.time()
            if current_time - detector.last_triggered_time > detector.cooldown:
                logger.info(f"Gesture Triggered: {current_gesture.value}")
                
                if current_gesture == Gesture.OPEN_PALM:
                    obs.next_scene()
                elif current_gesture == Gesture.FIST:
                    obs.toggle_mute()
                elif current_gesture == Gesture.ONE_FINGER:
                    obs.set_zoom(zoom_in=True) # Logic to be refined
                    # For visual confirmation of the command
                    pass
                elif current_gesture == Gesture.TWO_FINGERS:
                    obs.set_zoom(zoom_in=False)
                    pass
                elif current_gesture == Gesture.SWIPE_LEFT:
                    # Maybe prev scene?
                    pass
                elif current_gesture == Gesture.SWIPE_RIGHT:
                    # Maybe next scene?
                    obs.next_scene()
                    
                detector.last_triggered_time = current_time

        # 5. Calculate Auto-Crop
        # We process the frame through auto-crop before displaying
        # Note: We might want to show the full frame with overlay or the cropped one.
        # User requirement: "Window preview kamera... Auto-crop based on movement"
        # It's better to show the cropped view as the "output" that might be captured,
        # but for the streamer, maybe they want to see the full view to know where they are?
        # Let's show the cropped view as the main application output.
        
        display_frame = auto_crop.process(frame, landmarks)

        # 6. Draw Overlay (UI)
        # Add FPS
        frame_count += 1
        elapsed = time.time() - start_time
        if elapsed > 1.0:
            fps = frame_count / elapsed
            frame_count = 0
            start_time = time.time()

        cv2.putText(display_frame, f"FPS: {fps:.1f}", (10, 30), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # Add Gesture Status
        gesture_text = f"Gesture: {current_gesture.value}"
        color = (0, 255, 255) if current_gesture != Gesture.NONE else (200, 200, 200)
        cv2.putText(display_frame, gesture_text, (10, 70), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
        
        # Add OBS Status
        obs_status = "OBS: Connected" if obs.is_connected else "OBS: Disconnected"
        obs_color = (0, 255, 0) if obs.is_connected else (0, 0, 255)
        cv2.putText(display_frame, obs_status, (10, 110), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, obs_color, 2)

        # 7. Show Display
        cv2.imshow("Smart Gesture Camera", display_frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break

    # Cleanup
    camera.release()
    obs.disconnect()
    cv2.destroyAllWindows()
    logger.info("Application exited.")

if __name__ == "__main__":
    main()
