import tkinter as tk
from register_face import capture_faces
from tkinter import messagebox
from assets.theme import *


def main():
    def register_student():
        name = entry_name.get()
        if name.strip():
            capture_faces(name)

    def start_attendance():
        try:
            import recognize_attendance
        except Exception:
            messagebox.showerror(
                "Missing dependency",
                "Recognition module failed to import. Ensure project files are present."
            )
            return

        demo = demo_var.get()

        if not demo and not getattr(recognize_attendance, "_deepface_available", False):
            messagebox.showerror(
                "Missing dependency",
                "DeepFace or related dependencies are not installed in this Python environment.\n"
                "Install them or run the app with the Python interpreter that has DeepFace (e.g. `py -3.11`)."
            )
            return

        # If camera can't be opened, offer to switch to demo mode automatically
        try:
            cam = recognize_attendance._open_camera()
            if cam is None:
                if not demo:
                    if messagebox.askyesno("Camera not available", "Camera could not be opened. Run in Demo mode instead?"):
                        demo_var.set(True)
                        demo = True
                    else:
                        return
            else:
                # release the test camera handle
                try:
                    cam.release()
                except Exception:
                    pass
        except Exception:
            # ignore camera test failures and proceed with demo flag
            pass

        # run recognition in a background thread so the GUI stays responsive
        import threading

        t = threading.Thread(target=lambda: recognize_attendance.start_recognition(demo_mode=demo), daemon=True)
        t.start()

    root = tk.Tk()
    root.title("Smart Face Recognition Attendance System")
    root.geometry("520x420")
    root.configure(bg=BG_COLOR)
    root.resizable(False, False)

    card = tk.Frame(root, bg=CARD_COLOR, bd=0)
    card.place(relx=0.5, rely=0.5, anchor="center", width=460, height=360)

    tk.Label(card, text="Face Recognition Attendance",
             font=FONT_TITLE, bg=CARD_COLOR,
             fg=ACCENT).pack(pady=20)

    tk.Label(card, text="Student Name",
             font=FONT_TEXT,
             bg=CARD_COLOR, fg=TEXT_COLOR).pack()

    entry_name = tk.Entry(card, font=FONT_TEXT, width=30)
    entry_name.pack(pady=10)

    demo_var = tk.BooleanVar(value=False)
    tk.Checkbutton(card, text="Demo mode (ORB matching)", variable=demo_var,
                   bg=CARD_COLOR, fg=TEXT_COLOR, font=FONT_TEXT, activebackground=CARD_COLOR,
                   selectcolor=CARD_COLOR).pack(pady=6)

    btn_register = tk.Button(
        card, text="Register Student",
        font=FONT_BTN, bg=BTN_COLOR, fg="white",
        width=22, command=register_student
    )
    btn_register.pack(pady=12)

    btn_attendance = tk.Button(
        card, text="Start Attendance",
        font=FONT_BTN, bg=ACCENT, fg="black",
        width=22, command=start_attendance
    )
    btn_attendance.pack(pady=12)

    tk.Label(card,
             text="Press Q to exit camera windows",
             bg=CARD_COLOR, fg="#94a3b8",
             font=("Segoe UI", 9)).pack(pady=10)

    root.mainloop()


if __name__ == "__main__":
    main()
