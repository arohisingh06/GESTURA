import numpy as np
import win32api, win32con

# Smoothing ke liye purani position yaad rakhni padegi
prev_x, prev_y = 0, 0

def get_angle(a, b, c):
    # a, b, c are (x, y) tuples
    radians = np.arctan2(c[1] - b[1], c[0] - b[0]) - np.arctan2(a[1] - b[1], a[0] - b[0])
    angle = np.abs(np.degrees(radians))
    if angle > 180:
        angle = 360 - angle
    return angle

def get_distance(landmark_list):
    if len(landmark_list) < 2: return 0
    (x1, y1), (x2, y2) = landmark_list[0], landmark_list[1]
    L = np.hypot(x2 - x1, y2 - y1)
    return L * 1000  # Simple multiplication for easier debugging

def move_mouse_smooth(target_x, target_y, smoothing=0.3):
    global prev_x, prev_y
    
    # Exponential Smoothing Formula
    # curr = prev + alpha * (target - prev)
    curr_x = prev_x + smoothing * (target_x - prev_x)
    curr_y = prev_y + smoothing * (target_y - prev_y)
    
    # Win32API Call - Extremely Fast
    win32api.SetCursorPos((int(curr_x), int(curr_y)))
    
    prev_x, prev_y = curr_x, curr_y