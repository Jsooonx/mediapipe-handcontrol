import cv2
import time
import math
import argparse
import pyautogui
from hand_tracker import HandTracker
from system_controller import SystemController

def get_distance(p1, p2):
    return math.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)

def main():
    parser = argparse.ArgumentParser(description="MediaPipe Hand Control for Windows")
    parser.add_argument("--dry-run", action="store_true", help="Test gestures without affecting the system OS")
    args = parser.parse_args()

    cam_w, cam_h = 640, 480
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, cam_w)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, cam_h)
    
    if not cap.isOpened():
        print("Error: Camera could not be accessed or is being used by another application.")
        return

    tracker = HandTracker(detection_con=0.7, track_con=0.7)
    sys_ctrl = SystemController()

    print("=== MediaPipe Hand Control Started ===")
    print("Press 'q' on the visualizer window to exit.")
    if args.dry_run:
        print("[DRY RUN MODE ACTIVE] Changes will not be applied to the Windows OS.")

    p_time = 0
    current_mode = "IDLE"
    last_stable_volume = None
    last_stable_brightness = None
    
    vol_history_raw = []
    bright_history_raw = []
    
    alt_tab_active = False
    anchor_x = 0
    ready_to_swipe = True
    joystick_status = "Neutral"
    
    vol_enter_debounce = 0
    bright_enter_debounce = 0
    alt_tab_enter_debounce = 0
    
    exit_fist_debounce = 0
    exit_open_debounce = 0
    alt_tab_exit_debounce = 0
    no_hand_debounce = 0

    while True:
        success, img = cap.read()
        if not success:
            print("Failed to grab frame from camera.")
            break
            
        img = cv2.flip(img, 1)
        img = tracker.find_hands(img, draw=True)
        lm_list = tracker.find_position(img, draw=False)
        
        status_text = f"Mode: {current_mode}"
        action_text = ""

        if len(lm_list) != 0:
            no_hand_debounce = 0
            
            # Hand scale normalization (wrist to middle finger base)
            wrist = (lm_list[0][1], lm_list[0][2])
            middle_base = (lm_list[9][1], lm_list[9][2])
            hand_scale = get_distance(wrist, middle_base)
            if hand_scale == 0:
                hand_scale = 1
                
            # Rotation-invariant finger state (wrist to tip vs wrist to PIP distance)
            wrist_pos = (lm_list[0][1], lm_list[0][2])
            
            def get_finger_status(tip_idx, pip_idx):
                dist_tip = get_distance(wrist_pos, (lm_list[tip_idx][1], lm_list[tip_idx][2]))
                dist_pip = get_distance(wrist_pos, (lm_list[pip_idx][1], lm_list[pip_idx][2]))
                return dist_tip > dist_pip * 1.12

            index_up = get_finger_status(8, 6)
            middle_up = get_finger_status(12, 10)
            ring_up = get_finger_status(16, 14)
            pinky_up = get_finger_status(20, 18)
            
            thumb_tip = (lm_list[4][1], lm_list[4][2])
            index_tip = (lm_list[8][1], lm_list[8][2])
            middle_tip = (lm_list[12][1], lm_list[12][2])
            pinky_tip = (lm_list[20][1], lm_list[20][2])
            index_base = (lm_list[5][1], lm_list[5][2])
            
            dist_thumb_base = get_distance(thumb_tip, index_base) / hand_scale
            
            is_vol_gesture = index_up and middle_up and not ring_up and not pinky_up
            is_bright_gesture = index_up and middle_up and ring_up and pinky_up
            is_alt_tab_gesture = (not index_up and not middle_up and not ring_up and not pinky_up) and (dist_thumb_base > 0.5)
            is_fist_gesture = (not index_up and not middle_up and not ring_up and not pinky_up) and (dist_thumb_base <= 0.5)

            if current_mode == "IDLE":
                if is_vol_gesture:
                    vol_enter_debounce += 1
                else:
                    vol_enter_debounce = 0
                    
                if is_bright_gesture:
                    bright_enter_debounce += 1
                else:
                    bright_enter_debounce = 0
                    
                if is_alt_tab_gesture:
                    alt_tab_enter_debounce += 1
                else:
                    alt_tab_enter_debounce = 0
                    
                if vol_enter_debounce >= 8:
                    current_mode = "VOLUME"
                    vol_history_raw.clear()
                    last_stable_volume = None
                    vol_enter_debounce = 0
                elif bright_enter_debounce >= 8:
                    current_mode = "BRIGHTNESS"
                    bright_history_raw.clear()
                    last_stable_brightness = None
                    bright_enter_debounce = 0
                elif alt_tab_enter_debounce >= 8:
                    current_mode = "ALT_TAB"
                    alt_tab_active = True
                    anchor_x = lm_list[0][1]
                    ready_to_swipe = True
                    joystick_status = "Neutral"
                    alt_tab_enter_debounce = 0
                    if not args.dry_run:
                        pyautogui.keyDown('alt')
                        pyautogui.press('tab')
                    else:
                        print("[DRY RUN] Alt Down + Tab Press")
                        
            elif current_mode == "VOLUME":
                status_text = "Mode: VOLUME"
                
                if is_fist_gesture:
                    exit_fist_debounce += 1
                else:
                    exit_fist_debounce = 0
                    
                if is_bright_gesture:
                    exit_open_debounce += 1
                else:
                    exit_open_debounce = 0
                    
                if exit_fist_debounce >= 5 or exit_open_debounce >= 5:
                    if last_stable_volume is not None:
                        action_text = f"Locked Vol: {int(last_stable_volume * 100)}%"
                        if not args.dry_run:
                            sys_ctrl.set_volume(last_stable_volume, force=True)
                    current_mode = "IDLE"
                    exit_fist_debounce = 0
                    exit_open_debounce = 0
                else:
                    dist_vol = get_distance(thumb_tip, index_tip) / hand_scale
                    vol_level = (dist_vol - 0.2) / (0.9 - 0.2)
                    vol_level = max(0.0, min(1.0, vol_level))
                    
                    if not args.dry_run:
                        sys_ctrl.set_volume(vol_level)
                        
                    vol_history_raw.append(vol_level)
                    if len(vol_history_raw) > 8:
                        vol_history_raw.pop(0)
                        
                    is_stable = False
                    if len(vol_history_raw) == 8:
                        if max(vol_history_raw) - min(vol_history_raw) < 0.03:
                            last_stable_volume = sum(vol_history_raw) / 8
                            is_stable = True
                            
                    lock_suffix = " [LOCKED]" if is_stable or last_stable_volume is not None else ""
                    action_text = f"Volume: {int(vol_level * 100)}%{lock_suffix}"
                    
                    color = (0, 255, 0) if is_stable else (255, 0, 255)
                    cv2.line(img, thumb_tip, index_tip, color, 3)
                    cv2.circle(img, thumb_tip, 8, color, cv2.FILLED)
                    cv2.circle(img, index_tip, 8, color, cv2.FILLED)
                    
            elif current_mode == "BRIGHTNESS":
                status_text = "Mode: BRIGHTNESS"
                
                if is_fist_gesture:
                    exit_fist_debounce += 1
                else:
                    exit_fist_debounce = 0
                    
                if exit_fist_debounce >= 5:
                    if last_stable_brightness is not None:
                        action_text = f"Locked Bright: {int(last_stable_brightness * 100)}%"
                        if not args.dry_run:
                            sys_ctrl.set_brightness(last_stable_brightness, force=True)
                    current_mode = "IDLE"
                    exit_fist_debounce = 0
                else:
                    dist_bright = get_distance(thumb_tip, pinky_tip) / hand_scale
                    bright_level = (dist_bright - 0.3) / (1.2 - 0.3)
                    bright_level = max(0.0, min(1.0, bright_level))
                    
                    if not args.dry_run:
                        sys_ctrl.set_brightness(bright_level)
                        
                    bright_history_raw.append(bright_level)
                    if len(bright_history_raw) > 8:
                        bright_history_raw.pop(0)
                        
                    is_stable = False
                    if len(bright_history_raw) == 8:
                        if max(bright_history_raw) - min(bright_history_raw) < 0.03:
                            last_stable_brightness = sum(bright_history_raw) / 8
                            is_stable = True
                            
                    lock_suffix = " [LOCKED]" if is_stable or last_stable_brightness is not None else ""
                    action_text = f"Brightness: {int(bright_level * 100)}%{lock_suffix}"
                    
                    color = (0, 255, 0) if is_stable else (0, 165, 255)
                    cv2.line(img, thumb_tip, pinky_tip, color, 3)
                    cv2.circle(img, thumb_tip, 8, color, cv2.FILLED)
                    cv2.circle(img, pinky_tip, 8, color, cv2.FILLED)
                    
            elif current_mode == "ALT_TAB":
                status_text = "Mode: ALT_TAB"
                wrist_x = lm_list[0][1]
                
                if not is_alt_tab_gesture:
                    alt_tab_exit_debounce += 1
                else:
                    alt_tab_exit_debounce = 0
                    
                if alt_tab_exit_debounce >= 5:
                    if not args.dry_run:
                        pyautogui.keyUp('alt')
                    else:
                        print("[DRY RUN] Alt Up")
                    action_text = "Alt+Tab Selected"
                    current_mode = "IDLE"
                    alt_tab_active = False
                    alt_tab_exit_debounce = 0
                else:
                    # Relative joystick logic
                    dx = wrist_x - anchor_x
                    if abs(dx) < 30:
                        ready_to_swipe = True
                        joystick_status = "Neutral"
                    elif dx > 60:
                        if ready_to_swipe:
                            joystick_status = "Swipe Right (Tab)"
                            if not args.dry_run:
                                pyautogui.press('tab')
                            else:
                                print("[DRY RUN] Tab Press")
                            ready_to_swipe = False
                    elif dx < -60:
                        if ready_to_swipe:
                            joystick_status = "Swipe Left (Shift+Tab)"
                            if not args.dry_run:
                                pyautogui.hotkey('shift', 'tab')
                            else:
                                print("[DRY RUN] Shift+Tab Press")
                            ready_to_swipe = False
                            
                    action_text = f"Joystick: {joystick_status} (dx: {dx})"
                    
                    color_left = (100, 100, 100)
                    thick_left = 2
                    text_color_left = (200, 200, 200)
                    
                    color_center = (100, 100, 100)
                    thick_center = 2
                    text_color_center = (200, 200, 200)
                    
                    color_right = (100, 100, 100)
                    thick_right = 2
                    text_color_right = (200, 200, 200)
                    
                    if dx < -60:
                        color_left = (0, 0, 255)
                        thick_left = cv2.FILLED
                        text_color_left = (255, 255, 255)
                    elif dx > 60:
                        color_right = (0, 0, 255)
                        thick_right = cv2.FILLED
                        text_color_right = (255, 255, 255)
                    elif abs(dx) < 30:
                        color_center = (0, 255, 0)
                        thick_center = cv2.FILLED
                        text_color_center = (255, 255, 255)
                        
                    cv2.line(img, (anchor_x - 150, 400), (anchor_x + 150, 400), (150, 150, 150), 2)
                    cv2.rectangle(img, (anchor_x - 120, 380), (anchor_x - 60, 420), color_left, thick_left)
                    cv2.rectangle(img, (anchor_x - 30, 380), (anchor_x + 30, 420), color_center, thick_center)
                    cv2.rectangle(img, (anchor_x + 60, 380), (anchor_x + 120, 420), color_right, thick_right)
                    
                    cv2.putText(img, "L", (anchor_x - 97, 408), cv2.FONT_HERSHEY_SIMPLEX, 0.6, text_color_left, 2)
                    cv2.putText(img, "C", (anchor_x - 7, 408), cv2.FONT_HERSHEY_SIMPLEX, 0.6, text_color_center, 2)
                    cv2.putText(img, "R", (anchor_x + 83, 408), cv2.FONT_HERSHEY_SIMPLEX, 0.6, text_color_right, 2)
                    
                    indicator_x = max(anchor_x - 150, min(anchor_x + 150, wrist_x))
                    cv2.circle(img, (indicator_x, 400), 10, (255, 255, 0), cv2.FILLED)
                    cv2.circle(img, (indicator_x, 400), 12, (255, 255, 255), 2)
                    
        else:
            no_hand_debounce += 1
            if no_hand_debounce >= 5:
                if current_mode == "VOLUME":
                    if last_stable_volume is not None:
                        if not args.dry_run:
                            sys_ctrl.set_volume(last_stable_volume, force=True)
                    current_mode = "IDLE"
                elif current_mode == "BRIGHTNESS":
                    if last_stable_brightness is not None:
                        if not args.dry_run:
                            sys_ctrl.set_brightness(last_stable_brightness, force=True)
                    current_mode = "IDLE"
                elif current_mode == "ALT_TAB":
                    if not args.dry_run:
                        pyautogui.keyUp('alt')
                    current_mode = "IDLE"
                    alt_tab_active = False

        c_time = time.time()
        fps = 1 / (c_time - p_time) if (c_time - p_time) > 0 else 30
        p_time = c_time
        
        cv2.putText(img, f"FPS: {int(fps)}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(img, status_text, (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
        if action_text:
            cv2.putText(img, action_text, (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            
        cv2.imshow("MediaPipe Hand Control", img)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
    print("=== Application Finished ===")

if __name__ == "__main__":
    main()
