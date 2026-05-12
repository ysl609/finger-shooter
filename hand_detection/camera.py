import cv2
from ._detector import HandDetector
import numpy as np
from multiprocessing import Process, Queue, Event
import time
from config import *


class CameraStream:
    """
    Camera stream with hand detection in background process.
    """
    
    def __init__(self):
        self.queue = Queue(maxsize=1) 
        self.start_event = Event()
        self.p = None
    
    def start(self):
        self.p = Process(target=self._run)  
        self.p.daemon = True  
        self.p.start()
    
    def terminate(self):
        if self.p is not None:
            if self.p.is_alive():
                self.p.terminate()
                self.p.join(timeout=2)  
                if self.p.is_alive():
                    self.p.kill()
            self.p = None 
        
    def _run(self):
        cap = cv2.VideoCapture(CAM_ID) 
        detector = HandDetector(maxHands=2, detectionCon=0.8)
        display = np.zeros((CAM_WINDOW_H, CAM_WINDOW_W, 3), dtype='uint8')
        p_hand_state = {'Left': None, 'Right': None} 
        pTime = 0
        
        cv2.namedWindow("webcam", cv2.WINDOW_NORMAL)
        cv2.moveWindow("webcam", CAM_WIN_X, CAM_WIN_Y)
        cv2.namedWindow("hand tracking", cv2.WINDOW_NORMAL)
        cv2.moveWindow("hand tracking", HAND_WIN_X, HAND_WIN_Y)

        while cap.isOpened():
            ok, img = cap.read()
            if not ok:
                print("Cannot receive frame")
                break
            
            img = cv2.resize(img, (CAM_WINDOW_W, CAM_WINDOW_H)) 
            img = cv2.flip(img, 1) 

            hands = detector.findHands(img, flipType=False)  
            hands_data = [] 

            if display.any():
                display.fill(0)  # empty the display
            detector.drawHands(display) 

            """
            send hands data
            """
            if hands:
                for h in hands:
                    fingers = detector.fingersUp(h)
                    hand_type = h["type"]  
                    hand_center = h["center"]
                    gesture, p_hand_state[hand_type] = self._detect_gesture_static(
                        fingers, 
                        p_hand_state[hand_type] 
                    )
                    
                    hd = {
                        'type': hand_type,
                        'center': hand_center,
                        'fingers': fingers,  
                        'gesture': gesture
                    }
                    hands_data.append(hd)

                    if hand_type == "Right":
                        draw_center_point(img, hand_center)
                        draw_center_point(display, hand_center)

                if self.start_event.is_set():
                    # keep only the newest item 
                    if not self.queue.empty():
                        self.queue.get_nowait()  
                    self.queue.put(hands_data, block=False)  

            """
            opencv display
            """
            fps, pTime = get_FPS(pTime)  
            display_FPS(img, fps)

            draw_hint_box(img, HAND_AREA_X1, HAND_AREA_Y1, HAND_AREA_W, HAND_AREA_H)
            cv2.imshow("webcam", cv2.resize(img, (0,0), fx=0.5,fy=0.5))  
            draw_hint_box(display, HAND_AREA_X1, HAND_AREA_Y1, HAND_AREA_W, HAND_AREA_H)
            cv2.imshow("hand tracking", display)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                cap.release()
                cv2.destroyAllWindows()
                break
    

    @staticmethod
    def _detect_gesture_static(fingers: list, p_hand_state) -> tuple:
        hand_open = (fingers.count(1) >= 4)
        hand_fist = (fingers.count(0) >= 4)
        index_up = (fingers[1] == 1 and fingers.count(0) >= 3)
        
        if hand_open:
            c_hand_state = 'open'
        elif hand_fist:
            c_hand_state = 'fist'
        elif index_up:
            c_hand_state = 'index'
        else:
            c_hand_state = None 
        
        gesture = None  
        if p_hand_state == c_hand_state:
            gesture = c_hand_state
        elif p_hand_state == 'index' and c_hand_state == 'fist':
            gesture = 'bowing'
        elif p_hand_state == 'open' and c_hand_state == 'fist':
            gesture = 'grab'
        
        return gesture, c_hand_state


def get_FPS(pTime):
    cTime = time.time()  
    fps = int(1 / (cTime - pTime)) 
    return fps, cTime

def display_FPS(img, fps):
    cv2.putText(img, f"FPS : {fps}", (10, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                BLACK, 2)


def draw_center_point(img, hand_center):
    """Hint center point for better movement visualization"""
    cv2.circle(img, hand_center, 10, GREEN, -1)


def draw_hint_box(img, x1, y1, w, h):
    """Hint box to keep hands visible"""
    cv2.rectangle(img, (x1, y1, w, h), GREEN, 3)
    cv2.putText(img, "Place hands here", (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, GREEN, 2)
