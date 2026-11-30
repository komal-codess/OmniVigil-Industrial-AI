import cv2
import sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

# 1. Webcam start karna (DirectShow on Windows for instant capture)
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW) if sys.platform.startswith('win') else cv2.VideoCapture(0)
if not cap.isOpened():
    cap = cv2.VideoCapture(0)

print("OmniVigil Vision: Camera Started! (Press 'q' in the window to stop)")

while True:
    # 2. Camera se har ek frame (photo) lena
    ret, frame = cap.read()
    
    if not ret:
        break

    # 3. Image ko 'Grayscale' (Black & White) mein badalna 
    # (AI ke liye B&W images process karna easy hota hai)
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # 4. Simple Edge Detection (Kinaare dhundna)
    # Agar kisi cheez par 'Crack' hoga, toh uske edges sharp dikhenge
    edges = cv2.Canny(gray, 100, 200)

    # 5. Dono windows dikhana (Original aur AI Processing)
    cv2.imshow('OmniVigil: Real-time Feed', frame)
    cv2.imshow('OmniVigil: Defect Scanner (Edges)', edges)

    # 6. 'q' dabane par band karna
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Camera band karna aur windows hatana
cap.release()
cv2.destroyAllWindows()