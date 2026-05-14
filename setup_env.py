"""
setup_env.py — One-time environment setup script.
Run this ONCE before running main_launcher.py:

    python setup_env.py

It installs all required packages into the current Python interpreter.
"""
import subprocess
import sys
import os

REQUIRED = [
    "opencv-contrib-python==4.11.0.86",
    "mediapipe",
    "deepface==0.0.93",
    "dollarpy",
    "numpy",
    "tensorflow",
]

def install(package):
    print(f"Installing {package} ...")
    result = subprocess.run(
        [sys.executable, "-m", "pip", "install", package, "--quiet"],
        capture_output=True, text=True
    )
    if result.returncode == 0:
        print(f"  OK: {package}")
    else:
        print(f"  FAILED: {package}")
        print(result.stderr[:300])

if __name__ == "__main__":
    print(f"Python: {sys.executable}")
    print(f"Version: {sys.version}")
    print("-" * 50)
    for pkg in REQUIRED:
        install(pkg)
    print("-" * 50)
    print("Setup complete. Now run:  python main_launcher.py")
