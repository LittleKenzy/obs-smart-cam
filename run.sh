#!/bin/bash
# Get the directory of this script
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$DIR"

# Function to find suitable python
find_python() {
    if command -v python3.11 &> /dev/null; then
        echo "python3.11"
    elif command -v python3.10 &> /dev/null; then
        echo "python3.10"
    elif command -v python3 &> /dev/null; then
        # Check version of python3
        VER=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
        if [[ "$VER" == "3.13" ]]; then
            echo "WARNING: Python 3.13 detected, which may not support MediaPipe." >&2
        fi
        echo "python3"
    else
        echo "python3"
    fi
}

PYTHON_CMD=$(find_python)
echo "Using Python: $PYTHON_CMD"

# Check if venv matches the desired python version
if [ -d "venv" ]; then
    VENV_VER=$(./venv/bin/python --version 2>&1)
    TARGET_VER=$($PYTHON_CMD --version 2>&1)
    if [ "$VENV_VER" != "$TARGET_VER" ]; then
        echo "Virtual environment version mismatch ($VENV_VER vs $TARGET_VER). Recreating..."
        rm -rf venv
    fi
fi

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    $PYTHON_CMD -m venv venv
    ./venv/bin/pip install -r requirements.txt
    if [ ! -f "requirements.txt" ]; then
        ./venv/bin/pip install "opencv-python" "mediapipe" "obs-websocket-py" "numpy" "pyautogui" "pyyaml"
        # Downgrade protobuf if needed (common issue with mediapipe)
        ./venv/bin/pip install "protobuf<3.21"
    fi
fi

# Run the application
echo "Starting Smart Gesture Camera..."
./venv/bin/python -m smart_cam.main
