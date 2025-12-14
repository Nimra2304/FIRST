import cv2
import os
import sys
try:
    # tkinter may not be available when this module is executed alone
    from tkinter import messagebox
except Exception:
    messagebox = None

def capture_faces(student_name):
    save_dir = f"dataset/{student_name}"
    os.makedirs(save_dir, exist_ok=True)

    # helper to open camera with best backend on Windows (DirectShow avoids some MSMF issues)
    def open_camera():
        backends = [cv2.CAP_ANY]
        if sys.platform.startswith("win"):
            backends = [cv2.CAP_MSMF, cv2.CAP_DSHOW, cv2.CAP_ANY]

        for idx in range(0, 5):
            for b in backends:
                try:
                    cam = cv2.VideoCapture(idx, b)
                    if cam is not None and cam.isOpened():
                        try:
                            print(f"Opened camera index={idx} backend={b}")
                        except Exception:
                            pass
                        return cam
                    if cam is not None:
                        cam.release()
                except Exception:
                    continue
        return None

    cam = open_camera()
    if cam is None:
        msg = "Unable to open the camera. Close other camera apps and check camera permissions."
        if messagebox:
            messagebox.showerror("Camera Error", msg)
        else:
            print(msg)
        return
    img_count = 0

    while True:
        ret, frame = cam.read()
        cv2.putText(frame, "Press Q to Save & Exit",
                    (20, 30), cv2.FONT_HERSHEY_SIMPLEX,
                    0.8, (0, 255, 0), 2)

        if ret:
            cv2.imshow("Student Registration", frame)
            cv2.imwrite(f"{save_dir}/{img_count}.jpg", frame)
            img_count += 1
        else:
            # failed to read frame; short wait to avoid busy loop
            cv2.waitKey(100)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cam.release()
    cv2.destroyAllWindows()
