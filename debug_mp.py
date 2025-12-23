import sys
import os

print(f"Python Executable: {sys.executable}")
print(f"Python Version: {sys.version}")

try:
    import mediapipe
    print(f"MediaPipe Location: {os.path.dirname(mediapipe.__file__)}")
    print(f"MediaPipe Version: {getattr(mediapipe, '__version__', 'unknown')}")
    
    print("Contents of mediapipe module:")
    print(dir(mediapipe))
    
    try:
        import mediapipe.python.solutions as solutions
        print("Successfully imported mediapipe.python.solutions directly.")
    except ImportError as e:
        print(f"Failed to import mediapipe.python.solutions: {e}")

    try:
        print(f"mp.solutions: {mediapipe.solutions}")
    except AttributeError:
        print("mp.solutions does NOT exist.")

except ImportError as e:
    print(f"Failed to import mediapipe: {e}")

try:
    import google.protobuf
    print(f"Protobuf Version: {google.protobuf.__version__}")
    print(f"Protobuf Location: {os.path.dirname(google.protobuf.__file__)}")
except ImportError:
    print("Protobuf not installed.")
