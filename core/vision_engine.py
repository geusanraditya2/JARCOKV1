"""Optional hand gesture recognition. Camera access begins in start_capture only."""
import threading


def classify(points):
    """Classify an upright hand using normalized landmark positions."""
    fingers = [points[tip].y < points[tip - 2].y for tip in (8, 12, 16, 20)]
    thumb_up = points[4].y < points[3].y < points[2].y
    if all(fingers):
        return 'open palm'
    if not any(fingers) and thumb_up:
        return 'thumbs up'
    if not any(fingers):
        return 'closed fist'
    return 'unknown'


def start_capture(stop, frame_callback, gesture_callback):
    import cv2
    import mediapipe as mp
    camera = cv2.VideoCapture(0)
    try:
        if not camera.isOpened():
            raise RuntimeError('Camera could not be opened.')
        with mp.solutions.hands.Hands(max_num_hands=1, min_detection_confidence=0.6) as hands:
            while not stop.is_set():
                ok, frame = camera.read()
                if not ok:
                    raise RuntimeError('Camera frame could not be read.')
                frame = cv2.flip(frame, 1)
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                result = hands.process(rgb)
                gesture = 'no hand'
                if result.multi_hand_landmarks:
                    landmarks = result.multi_hand_landmarks[0]
                    gesture = classify(landmarks.landmark)
                    mp.solutions.drawing_utils.draw_landmarks(
                        frame, landmarks, mp.solutions.hands.HAND_CONNECTIONS)
                    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                frame_callback(rgb)
                gesture_callback(gesture)
    finally:
        camera.release()

