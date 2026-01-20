import cv2
import mediapipe as mp
import numpy as np
import math

# =========================
# CONFIG
# =========================
VOXEL_SIZE = 70          # BIG cube
ERASE_RADIUS = 90
WINDOW_NAME = "AR Voxel Hand"

# =========================
# MEDIAPIPE SETUP
# =========================
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

# =========================
# CAMERA
# =========================
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

# =========================
# STORAGE
# =========================
voxels = set()

# =========================
# HELPERS
# =========================
def is_finger_open(tip, pip):
    return tip.y < pip.y

def draw_hologram_voxel(frame, x, y):
    s = VOXEL_SIZE
    d = s // 3
    alpha = 0.55

    # BLUE HOLOGRAM COLORS (BGR)
    front = (255, 140, 40)
    top   = (220, 110, 30)
    side  = (180, 90, 20)

    overlay = frame.copy()

    # FRONT FACE
    cv2.rectangle(overlay, (x, y), (x+s, y+s), front, -1)

    # TOP FACE
    cv2.fillPoly(
        overlay,
        [np.array([
            (x, y),
            (x+d, y-d),
            (x+s+d, y-d),
            (x+s, y)
        ])],
        top
    )

    # SIDE FACE
    cv2.fillPoly(
        overlay,
        [np.array([
            (x+s, y),
            (x+s+d, y-d),
            (x+s+d, y+s-d),
            (x+s, y+s)
        ])],
        side
    )

    # TRANSPARENCY BLEND
    cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)

    # GLOW OUTLINE
    cv2.rectangle(frame, (x, y), (x+s, y+s), (255, 220, 120), 2)

# =========================
# MAIN LOOP
# =========================
cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL)

try:
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        h, w, _ = frame.shape
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = hands.process(rgb)

        if result.multi_hand_landmarks:
            for hand in result.multi_hand_landmarks:
                lm = hand.landmark

                index_tip = lm[8]
                thumb_tip = lm[4]

                # PINCH DISTANCE
                pinch_dist = math.dist(
                    (index_tip.x, index_tip.y),
                    (thumb_tip.x, thumb_tip.y)
                )

                # GRID SNAP
                gx = int(index_tip.x * w // VOXEL_SIZE) * VOXEL_SIZE
                gy = int(index_tip.y * h // VOXEL_SIZE) * VOXEL_SIZE

                # CREATE CUBE (PINCH)
                if pinch_dist < 0.035:
                    voxels.add((gx, gy))

                # ERASE CUBES (OPEN PALM)
                fingers_open = [
                    is_finger_open(lm[8], lm[6]),
                    is_finger_open(lm[12], lm[10]),
                    is_finger_open(lm[16], lm[14]),
                    is_finger_open(lm[20], lm[18]),
                ]

                if all(fingers_open):
                    cx = int(index_tip.x * w)
                    cy = int(index_tip.y * h)
                    voxels = {
                        (vx, vy) for (vx, vy) in voxels
                        if math.dist((vx, vy), (cx, cy)) > ERASE_RADIUS
                    }

                mp_draw.draw_landmarks(frame, hand, mp_hands.HAND_CONNECTIONS)

        # DRAW ALL VOXELS
        for vx, vy in voxels:
            draw_hologram_voxel(frame, vx, vy)

        cv2.imshow(WINDOW_NAME, frame)

        key = cv2.waitKey(1) & 0xFF
        if key in (27, ord('q')):
            break

        if cv2.getWindowProperty(WINDOW_NAME, cv2.WND_PROP_VISIBLE) < 1:
            break

finally:
    print("Closing camera safely...")
    cap.release()
    cv2.destroyAllWindows()
    hands.close()
