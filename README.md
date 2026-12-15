# AI Smart Attendance System (Flask + SQLite + Face Recognition)

## Features
- Flask web dashboard
- SQLite student and attendance database
- Face registration using a webcam
- OpenCV Haar face detection + LBPH recognition
- Daily duplicate-attendance prevention
- Date-wise attendance report

## Requirements
Recommended: Python 3.11 or 3.12. A working webcam is needed for face registration.
OpenCV GUI windows require a desktop session; this project is not suitable for a headless server without changes.

## Setup (Windows)
1. Extract the ZIP and open the project folder in VS Code.
2. Create a virtual environment:
   `py -3.11 -m venv .venv`
3. Activate it:
   `.venv\Scripts\activate`
4. Install packages:
   `python -m pip install --upgrade pip`
   `pip install -r requirements.txt`
5. Run:
   `python app.py`
6. Open `http://127.0.0.1:5000` in your browser.

## First use
1. Open **Students** and add a roll number and name.
2. The webcam window opens. Look at the camera and slowly change your head angle.
3. Register at least 5 face samples; 15 are collected by default. Press `q` to stop.
4. Click **Train face model**.
5. Open **Mark Attendance**, upload a clear face photo, and submit.
6. Open **Reports** to view attendance for a selected date.

## Important notes
- This is an educational prototype, not a secure biometric identity system.
- LBPH is a classical computer-vision recognizer, not a deep-learning model. Lighting, camera quality, pose and similar-looking faces can affect results.
- Obtain informed consent before collecting biometric data. Store the project securely and restrict access.
- For a real deployment, add authentication, HTTPS, audit logs, retention/deletion controls, anti-spoofing/liveness checks and stronger recognition.
- The model file and face images are generated locally in `face_data/`. The SQLite database is `attendance.db`.

## One-click Windows launcher
If Python 3.11 is installed and available as `py -3.11`, double-click `run_windows.bat`. It creates `.venv`, installs the dependencies and starts Flask. The first run requires internet access to download packages.
