import cv2
import os
import sys
from time import time

# Reduce noisy oneDNN/TensorFlow info messages for demo runs
os.environ.setdefault("TF_ENABLE_ONEDNN_OPTS", "0")

try:
    from deepface import DeepFace
    _deepface_available = True
    _deepface_error = None
except Exception as _e:
    DeepFace = None
    _deepface_available = False
    _deepface_error = _e

from attendance_utils import mark_attendance


def _open_camera():
    # Try multiple backends and indices to work around platform/driver issues
    backends = [cv2.CAP_ANY]
    if sys.platform.startswith("win"):
        # try MSMF then DSHOW then ANY
        backends = [cv2.CAP_MSMF, cv2.CAP_DSHOW, cv2.CAP_ANY]

    # Try camera indices 0..4
    for idx in range(0, 5):
        for b in backends:
            try:
                cam = cv2.VideoCapture(idx, b)
                if cam is not None and cam.isOpened():
                    # print selected backend/index for debugging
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


def start_recognition(demo_mode=False):
    if not _deepface_available:
        # If DeepFace isn't available, allow demo_mode to run a lightweight matcher
        if not demo_mode:
            raise RuntimeError(
                "DeepFace or its dependencies are not available: %s" % _deepface_error
            )

    cam = _open_camera(0)
    if cam is None:
        raise RuntimeError("Unable to open camera. Close other apps and check camera permissions.")

    marked = set()
    last_seen = {}
    # prepare demo matcher if requested
    demo_templates = {}
    if demo_mode:
        # load one image per person from dataset as template and compute ORB descriptors
        orb = cv2.ORB_create(1000)
        bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=False)
        for person in os.listdir("dataset"):
            person_dir = os.path.join("dataset", person)
            if not os.path.isdir(person_dir):
                continue
            # pick first image file
            files = [f for f in os.listdir(person_dir) if f.lower().endswith(('.jpg','.jpeg','.png'))]
            if not files:
                continue
            img_path = os.path.join(person_dir, files[0])
            try:
                tpl = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
                if tpl is None:
                    continue
                kp, des = orb.detectAndCompute(tpl, None)
                if des is None:
                    continue
                demo_templates[person] = (kp, des)
            except Exception:
                continue


def process_frame(frame, demo_mode=False, orb=None, bf=None, demo_templates=None):
    """Process a single BGR frame: return recognized person name or None.
    This is extracted for demo/testing so recognition can be invoked without a camera.
    """
    recognized_person = None
    if demo_mode:
        if orb is None or bf is None or demo_templates is None:
            return None
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        kp2, des2 = orb.detectAndCompute(gray, None)
        if des2 is None:
            return None
        best = (None, 0)
        for person, (kp1, des1) in demo_templates.items():
            try:
                matches = bf.knnMatch(des1, des2, k=2)
                good = 0
                for m, n in matches:
                    if m.distance < 0.75 * n.distance:
                        good += 1
                if good > best[1]:
                    best = (person, good)
            except Exception:
                continue
        if best[0] is not None and best[1] >= 20:
            recognized_person = best[0]
    else:
        result = DeepFace.find(
            img_path=frame,
            db_path="dataset",
            model_name="Facenet512",
            enforce_detection=False
        )

        if len(result) > 0 and len(result[0]) > 0:
            identity = result[0].iloc[0]["identity"]
            recognized_person = os.path.basename(os.path.dirname(identity))

    if recognized_person:
        # marking debounce handled by caller using marked/last_seen sets
        try:
            mark_attendance(recognized_person)
        except Exception:
            pass
        return recognized_person

    return None

    while True:
        ret, frame = cam.read()
        if not ret:
            # avoid tight loop if camera fails to provide frames
            cv2.waitKey(100)
            continue

        # process the frame (recognize and mark)
        try:
            person = process_frame(frame, demo_mode=demo_mode, orb=locals().get('orb', None), bf=locals().get('bf', None), demo_templates=demo_templates)
            if person:
                cv2.putText(frame, f"Present: {person}", (30, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        except Exception:
            pass

        cv2.imshow("Attendance Recognition", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cam.release()
    cv2.destroyAllWindows()
