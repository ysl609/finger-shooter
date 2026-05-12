"""
Real-time Hand Detection Module for Pygame games.


Overview:
─────────
This module uses a multiprocessing architecture to avoid blocking the game loop
while performing intensive hand tracking operations.

Usage:
──────
    from hand_detection.camera import CameraStream
    
    camera = CameraStream()
    q = camera.queue
    start_event = camera.start_event

    # Start hand detection in subprocess
    camera.start()
    
    # In game loop
    start_event.set()

    if not queue.empty():
        hands_data = q.get_nowait()
        player.process_hand_gesture(hands_data)
    
    camera.terminate()

Data Structure:
───────────────
Each hand in hands_data list:
    {
        'type': 'Right' | 'Left',
        'center': (cx, cy),                  # Hand palm center (pixels)
        'fingers': [1, 0, 1, 1, 0, ...],     # Which fingers are up (5 values)
        'gesture': 'open', 'fist', 'index', ...  # Gesture input to trigger player actions
    }

"""

from .camera import CameraStream


__all__ = ['camera']  
