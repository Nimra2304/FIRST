import cv2
import sys

backends = [cv2.CAP_ANY]
if sys.platform.startswith('win'):
    backends = [cv2.CAP_MSMF, cv2.CAP_DSHOW, cv2.CAP_ANY]

print('Testing camera indices 0..4 and backends:', backends)
for idx in range(5):
    for b in backends:
        try:
            cam = cv2.VideoCapture(idx, b)
            ok = cam is not None and cam.isOpened()
            print(f'index={idx} backend={b} -> opened={ok}')
            if ok:
                cam.release()
        except Exception as e:
            print(f'index={idx} backend={b} -> error: {e}')

print('Test complete')
