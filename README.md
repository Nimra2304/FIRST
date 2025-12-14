Face Recognition Attendance

This repository contains a face-recognition attendance demo built with OpenCV and an optional DeepFace backend.

Included files:
- The full project source
- `attendance.csv` (current attendance log)

Quick start (recommended system Python 3.11):

1. Install dependencies:

```powershell
cd "C:\Users\A B C\Desktop\AI PROJECT"
py -3.11 -m pip install -r requirements.txt
```

2. Run the GUI (use Demo mode if camera has issues):

```powershell
py -3.11 main_app.py
```

3. Run the headless demo (no camera required):

```powershell
py -3.11 demo_runner.py
```

Notes:
- `attendance.csv` is included in the repository and will be updated when attendance is marked.
- For private sharing (only invited users can view), create a private repository and invite collaborators (teacher and partners). GitHub does not support "unlisted" repos; use a private repo + collaborator invites instead.
