import cv2
import mediapipe as mp
import pyautogui
import random
import util
from pynput.mouse import Button, Controller

# Initializing fast mouse controller
mouse = Controller()
screen_width, screen_height = pyautogui.size()

# MediaPipe Setup (Newer Import Style)
from mediapipe.python.solutions import hands as mp_hands
from mediapipe.python.solutions import drawing_utils as mp_draw

hands = mp_hands.Hands(
    static_image_mode=False,
    model_complexity=1,
    min_detection_confidence=0.8, # Confidence thoda badha diya hai accuracy ke liye
    min_tracking_confidence=0.8,
    max_num_hands=1
)

def detect_gesture(frame, landmark_list, processed):
    if len(landmark_list) >= 21:
        # Distance checks
        # Thumb Tip (4) to Index MCP (5) - Mouse Movement ke liye
        move_dist = util.get_distance([landmark_list[4], landmark_list[5]])
        
        # Angle checks (Accuracy badhane ke liye)
        # Index angle: 5-6-8 (Seedha = 180, Folded = < 60)
        index_angle = util.get_angle(landmark_list[5], landmark_list[6], landmark_list[8])
        # Middle angle: 9-10-12 (Check karne ke liye ki sirf index fold hai ya middle bhi)
        middle_angle = util.get_angle(landmark_list[9], landmark_list[10], landmark_list[12])

        # --- 1. MOUSE MOVEMENT ---
        # Movement tabhi hogi jab Index finger seedhi ho (> 150 degree)
        if index_angle > 150 and move_dist < 100:
            x = int(landmark_list[8][0] * screen_width)
            y = int(landmark_list[8][1] * screen_height)
            util.move_mouse_smooth(x, y, smoothing=0.2)
            cv2.putText(frame, "Moving", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)

        # --- 2. LEFT CLICK (Jaisa tumhare screenshot mein hai) ---
        # Agar Index finger fold ho (< 70) aur Middle seedhi ho (> 150)
        elif index_angle < 70 and middle_angle > 150:
            mouse.press(Button.left)
            mouse.release(Button.left)
            cv2.putText(frame, "LEFT CLICK", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            # Thoda delay taaki ek baar fold karne par 10 click na ho
            cv2.waitKey(200)

        # --- 3. RIGHT CLICK ---
        # Agar Middle finger fold ho (< 70) aur Index seedhi ho (> 150)
        elif middle_angle < 70 and index_angle > 150:
            mouse.press(Button.right)
            mouse.release(Button.right)
            cv2.putText(frame, "RIGHT CLICK", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            cv2.waitKey(200)

def main():
    cap = cv2.VideoCapture(0)
    
    # Performance hack: Frame size thoda kam kar do process fast hoga
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    try:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret: break
            
            frame = cv2.flip(frame, 1)
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            processed = hands.process(frame_rgb)

            landmark_list = []
            if processed.multi_hand_landmarks:
                hand_landmarks = processed.multi_hand_landmarks[0]
                mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
                
                for lm in hand_landmarks.landmark:
                    landmark_list.append((lm.x, lm.y))

                detect_gesture(frame, landmark_list, processed)

            cv2.imshow('GESTURA - Pro Version', frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()

if __name__ == '__main__':
    main()