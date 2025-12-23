@echo off
echo Installing requirements...
pip install -r requirements.txt
pip install pyinstaller

echo Building executable...
pyinstaller --noconfirm --clean smart_cam.spec

echo Build complete. Check the 'dist' folder.
pause
