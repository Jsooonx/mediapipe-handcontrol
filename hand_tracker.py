import cv2
import mediapipe as mp

class HandTracker:
    """
    Wrapper class for MediaPipe Hands to detect hands and
    extract hand landmark positions.
    """
    def __init__(self, mode=False, max_hands=1, detection_con=0.7, track_con=0.7):
        self.mode = mode
        self.max_hands = max_hands
        self.detection_con = detection_con
        self.track_con = track_con
        
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=self.mode,
            max_num_hands=self.max_hands,
            min_detection_confidence=self.detection_con,
            min_tracking_confidence=self.track_con
        )
        self.mp_draw = mp.solutions.drawing_utils
        self.results = None

    def find_hands(self, img, draw=True):
        """
        Detects hands in the image frame and draws skeleton if draw=True.
        """
        # Convert image to RGB for MediaPipe
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        self.results = self.hands.process(img_rgb)
        
        if self.results.multi_hand_landmarks:
            for hand_lms in self.results.multi_hand_landmarks:
                if draw:
                    self.mp_draw.draw_landmarks(
                        img, hand_lms, self.mp_hands.HAND_CONNECTIONS,
                        self.mp_draw.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=2),
                        self.mp_draw.DrawingSpec(color=(0, 0, 255), thickness=2)
                    )
        return img

    def find_position(self, img, hand_no=0, draw=False):
        """
        Returns a list of hand landmarks containing:
        (id, pixel_x, pixel_y, norm_x, norm_y, norm_z)
        """
        lm_list = []
        if self.results and self.results.multi_hand_landmarks:
            if len(self.results.multi_hand_landmarks) > hand_no:
                my_hand = self.results.multi_hand_landmarks[hand_no]
                h, w, c = img.shape
                for idx, lm in enumerate(my_hand.landmark):
                    cx, cy = int(lm.x * w), int(lm.y * h)
                    # Store pixel coordinates and normalized coordinates (0.0 - 1.0)
                    lm_list.append((idx, cx, cy, lm.x, lm.y, lm.z))
                    if draw:
                        cv2.circle(img, (cx, cy), 6, (255, 0, 0), cv2.FILLED)
        return lm_list
