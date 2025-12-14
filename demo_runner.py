import os
import cv2
from recognize_attendance import process_frame


def run_demo():
    dataset_dir = "dataset"
    if not os.path.isdir(dataset_dir):
        print("No dataset/ folder found. Register students first or add folders with images.")
        return

    # Build ORB matcher and templates similar to recognition demo
    orb = cv2.ORB_create(1000)
    bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=False)
    templates = {}
    for person in os.listdir(dataset_dir):
        person_dir = os.path.join(dataset_dir, person)
        if not os.path.isdir(person_dir):
            continue
        files = [f for f in os.listdir(person_dir) if f.lower().endswith(('.jpg','.jpeg','.png'))]
        if not files:
            continue
        img_path = os.path.join(person_dir, files[0])
        img = cv2.imread(img_path)
        if img is None:
            continue
        kp, des = orb.detectAndCompute(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), None)
        if des is None:
            continue
        templates[person] = (kp, des)

    if not templates:
        print("No templates found in dataset/. Do register at least one student (take photos).")
        return

    print("Found templates for:", list(templates.keys()))

    # Iterate template images again and simulate recognition
    for person, (kp, des) in templates.items():
        sample_img_path = None
        person_dir = os.path.join(dataset_dir, person)
        files = [f for f in os.listdir(person_dir) if f.lower().endswith(('.jpg','.jpeg','.png'))]
        if files:
            sample_img_path = os.path.join(person_dir, files[0])
        if not sample_img_path:
            continue
        frame = cv2.imread(sample_img_path)
        if frame is None:
            continue
        name = process_frame(frame, demo_mode=True, orb=orb, bf=bf, demo_templates=templates)
        print(f"Processed {sample_img_path} -> recognized: {name}")

    print("Demo run complete. Check attendance.csv for added entries.")


if __name__ == '__main__':
    run_demo()
