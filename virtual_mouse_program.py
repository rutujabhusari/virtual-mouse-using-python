import cv2
import mediapipe as mp
import pyautogui
import time
import tkinter as tk
from tkinter import messagebox
import os


USERNAME = "admin"
PASSWORD = "1234"


def login():
    username = username_entry.get()
    password = password_entry.get()

    if username == USERNAME and password == PASSWORD:
        login_window.destroy()
        start_virtual_mouse()
    else:
        messagebox.showerror(
            "Login Failed",
            "Invalid Username or Password"
        )


login_window = tk.Tk()
login_window.title("Virtual Mouse - Login")
login_window.geometry("400x300")
login_window.resizable(False, False)

title_label = tk.Label(
    login_window,
    text="VIRTUAL MOUSE",
    font=("Arial", 22, "bold")
)
title_label.pack(pady=20)

username_label = tk.Label(
    login_window,
    text="Username",
    font=("Arial", 12)
)
username_label.pack()

username_entry = tk.Entry(
    login_window,
    font=("Arial", 12),
    width=25
)
username_entry.pack(pady=5)

password_label = tk.Label(
    login_window,
    text="Password",
    font=("Arial", 12)
)
password_label.pack()

password_entry = tk.Entry(
    login_window,
    font=("Arial", 12),
    width=25,
    show="*"
)
password_entry.pack(pady=5)

login_button = tk.Button(
    login_window,
    text="LOGIN",
    font=("Arial", 12, "bold"),
    command=login,
    width=15
)
login_button.pack(pady=20)

info_label = tk.Label(
    login_window,
    text="Username: admin   Password: 1234",
    font=("Arial", 9)
)
info_label.pack()


def start_virtual_mouse():

    mp_hands = mp.solutions.hands
    mp_draw = mp.solutions.drawing_utils

    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=1,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.7
    )

    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        messagebox.showerror(
            "Camera Error",
            "Camera could not be opened."
        )
        return

    screen_width, screen_height = pyautogui.size()

    last_action_time = 0
    click_delay = 0.5
    scroll_delay = 0.35

    screenshot_folder = os.path.join(
        os.path.expanduser("~"),
        "Pictures",
        "Screenshots"
    )

    os.makedirs(
        screenshot_folder,
        exist_ok=True
    )

    prev_x = 0
    prev_y = 0
    smoothing = 5

    while True:

        success, frame = cap.read()

        if not success:
            break

        frame = cv2.flip(frame, 1)

        rgb_frame = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        results = hands.process(rgb_frame)

        gesture = "NO HAND"

        if results.multi_hand_landmarks:

            for hand_landmarks in results.multi_hand_landmarks:

                mp_draw.draw_landmarks(
                    frame,
                    hand_landmarks,
                    mp_hands.HAND_CONNECTIONS
                )

                lm = hand_landmarks.landmark

                thumb_tip = lm[4]
                index_tip = lm[8]
                middle_tip = lm[12]
                ring_tip = lm[16]
                pinky_tip = lm[20]

                index_pip = lm[6]
                middle_pip = lm[10]
                ring_pip = lm[14]
                pinky_pip = lm[18]

                index_up = index_tip.y < index_pip.y
                middle_up = middle_tip.y < middle_pip.y
                ring_up = ring_tip.y < ring_pip.y
                pinky_up = pinky_tip.y < pinky_pip.y

                thumb_up = thumb_tip.x < lm[3].x

                current_time = time.time()

                # ================================================
                # 1. CURSOR - INDEX ONLY
                # ================================================

                if (
                    index_up
                    and not middle_up
                    and not ring_up
                    and not pinky_up
                    and not thumb_up
                ):

                    x = int(index_tip.x * screen_width)
                    y = int(index_tip.y * screen_height)

                    smooth_x = prev_x + (x - prev_x) / smoothing
                    smooth_y = prev_y + (y - prev_y) / smoothing

                    pyautogui.moveTo(
                        int(smooth_x),
                        int(smooth_y)
                    )

                    prev_x = smooth_x
                    prev_y = smooth_y

                    gesture = "CURSOR"

                # ================================================
                # 2. LEFT CLICK - THUMB + INDEX
                # ================================================

                elif (
                    thumb_up
                    and index_up
                    and not middle_up
                    and not ring_up
                    and not pinky_up
                ):

                    if current_time - last_action_time > click_delay:

                        pyautogui.click()

                        last_action_time = current_time

                    gesture = "LEFT CLICK"

                # ================================================
                # 3. RIGHT CLICK - ALL 5 FINGERS
                # ================================================

                elif (
                    thumb_up
                    and index_up
                    and middle_up
                    and ring_up
                    and pinky_up
                ):

                    if current_time - last_action_time > click_delay:

                        pyautogui.rightClick()

                        last_action_time = current_time

                    gesture = "RIGHT CLICK"

                # ================================================
                # 4. SCREENSHOT - CLOSED FIST
                # ================================================

                elif (
                    not thumb_up
                    and not index_up
                    and not middle_up
                    and not ring_up
                    and not pinky_up
                ):

                    if current_time - last_action_time > click_delay:

                        filename = (
                            "Screenshot_"
                            + time.strftime("%Y%m%d_%H%M%S")
                            + ".png"
                        )

                        filepath = os.path.join(
                            screenshot_folder,
                            filename
                        )

                        screenshot = pyautogui.screenshot()
                        screenshot.save(filepath)

                        print("Screenshot saved:", filepath)

                        last_action_time = current_time

                    gesture = "SCREENSHOT"

                # ================================================
                # 5. SCROLL UP - 2 FINGERS
                # INDEX + MIDDLE
                # ================================================

                elif (
                    index_up
                    and middle_up
                    and not ring_up
                    and not pinky_up
                    and not thumb_up
                ):

                    if current_time - last_action_time > scroll_delay:

                        pyautogui.scroll(8)

                        last_action_time = current_time

                    gesture = "SCROLL UP"

                # ================================================
                # 6. SCROLL DOWN - 3 FINGERS
                # INDEX + MIDDLE + RING
                # ================================================

                elif (
                    index_up
                    and middle_up
                    and ring_up
                    and not pinky_up
                    and not thumb_up
                ):

                    if current_time - last_action_time > scroll_delay:

                        pyautogui.scroll(-8)

                        last_action_time = current_time

                    gesture = "SCROLL DOWN"

                # ================================================
                # 7. ZOOM IN - 4 FINGERS
                # ================================================

                elif (
                    index_up
                    and middle_up
                    and ring_up
                    and pinky_up
                    and not thumb_up
                ):

                    if current_time - last_action_time > click_delay:

                        pyautogui.hotkey("ctrl", "+")

                        last_action_time = current_time

                    gesture = "ZOOM IN"

                # ================================================
                # 8. ZOOM OUT - THUMB ONLY
                # ================================================

                elif (
                    thumb_up
                    and not index_up
                    and not middle_up
                    and not ring_up
                    and not pinky_up
                ):

                    if current_time - last_action_time > click_delay:

                        pyautogui.hotkey("ctrl", "-")

                        last_action_time = current_time

                    gesture = "ZOOM OUT"

                else:
                    gesture = "NO GESTURE"

        cv2.putText(
            frame,
            "Gesture: " + gesture,
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.9,
            (0, 255, 0),
            2
        )

        cv2.putText(
            frame,
            "Press Q to Quit",
            (20, 75),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

        cv2.imshow(
            "Virtual Mouse",
            frame
        )

        key = cv2.waitKey(1) & 0xFF

        if key == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()


login_window.mainloop()
