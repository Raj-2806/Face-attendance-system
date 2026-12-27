# Real-Time Multi-Face Detection for Automated Attendance

Detects faces from a webcam, recognizes registered people and records attendance once per day.

## Features
- Register a person from the webcam
- Detect several faces in one frame
- Save attendance to a SQLite database
- Simple Tkinter window

## Tech stack
Python, Dlib (detection), OpenCV LBPH (recognition), Tkinter, SQLite

## Run
On Windows, double-click `start.bat`. Or:
```bash
pip install -r requirements.txt
python main.py
```

## Privacy
Register people only with their permission. Face images (`data/`) and records
(`attendance.db`) stay on your computer and are excluded from Git.

## Limitations
- Accuracy drops with poor lighting or side views
- No protection against a printed photo of a face
- Accuracy has not been measured
