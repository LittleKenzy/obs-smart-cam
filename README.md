# Smart Gesture Camera for Streamers

A production-ready Python application that uses AI to detect hand gestures and control OBS Studio in real-time. Designed for streamers and VTubers.

## Features

- **Gesture Control**:
    - ✋ **Open Palm**: Switch to Next Scene
    - ✊ **Fist**: Toggle Mic Mute
    - ☝️ **One Finger**: Zoom In (Visual/Camera)
    - ✌️ **Two Fingers**: Zoom Out
    - 👈👉 **Swipe**: Scene Navigation
- **Auto-Crop**: Dynamically crops the camera to keep you in the center of the frame.
- **OBS Integration**: Seamlessly connects via WebSocket without external tools like Stream Deck.
- **Visual Feedback**: Real-time overlay of detected gestures and connection status.

## Requirements

- Python 3.10+
- Webcam
- OBS Studio with WebSocket enabled (Tools > WebSocket Server Settings)

## Installation

1.  **Clone the repository**:
    ```bash
    git clone <repository_url>
    cd smart_cam
    ```

2.  **Set up Virtual Environment**:
    ```bash
    python3 -m venv venv
    source venv/bin/activate  # Linux/Mac
    # venv\Scripts\activate   # Windows
    ```

3.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    # Or manually:
    pip install opencv-python mediapipe obs-websocket-py numpy pyautogui pyyaml
    ```

## Configuration

Edit `smart_cam/config/settings.yaml` to match your setup:

```yaml
camera:
  index: 0          # Change if you have multiple cameras
  
obs:
  host: "localhost"
  port: 4455
  password: "your_password" # Set this to match OBS WebSocket settings
```

## Running the Application

```bash
python -m smart_cam.main
# OR
python smart_cam/main.py
```

## Build Executable

To bundle this application into a standalone `.exe` or binary:

1.  Install PyInstaller:
    ```bash
    pip install pyinstaller
    ```

2.  Run the build command:
    ```bash
    pyinstaller smart_cam.spec
    ```

## Building for Windows

Since this project uses complex binary dependencies (MediaPipe, OpenCV), **you must run the build on a Windows machine**.

1.  Copy the entire project folder to your Windows machine.
2.  Install Python 3.10.
3.  Double-click `build_windows.bat`.
4.  The executable will be in the `dist/smart_cam` folder.

## Technology Stack

- **OpenCV**: Camera handling and image processing.
- **MediaPipe**: State-of-the-art hand tracking.
- **OBS-WebSocket**: Direct communication with streaming software.
