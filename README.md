# Finger Shooter
An interactive hand detection game built with pygame and MediaPipe. 

This project uses a multiprocessing architecture to avoid blocking the game loop while performing intensive hand tracking operations.

#### Demo video
[![IMAGE ALT TEXT](https://img.youtube.com/vi/kKMrOOCO20c/0.jpg)](https://www.youtube.com/watch?v=kKMrOOCO20c)

## Requirements
- Python 3.9 - 3.10

> Note: Python 3.11+ not recommended due to dependency compilation issues

### Dependencies
- `Pygame` 
- `MediaPipe`
- `OpenCV` 
- `numpy` 


## Quick Start

### 1. Clone the Repo
```bash
git clone https://github.com/ysl609/finger-shooter.git
cd finger-shooter
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the Game
```bash
python main.py
```

## Game Controls

### Hand Gestures (with camera enabled)
| Gesture | Action |
|---------|--------|
| `Wave right hand` | Move player left/right |
| Left hand: `Index finger up/down` | Shoot |
| `Wave right hand` (at menu/game over) | Start / Restart game |

### Keyboard (alternative)
| Key | Action |
|-----|--------|
| `←` / `→` | Move left/right |
| `Space` | Shoot |
| `Q` | Quit game |

## Project Structure
```
finger_shooter/
├── main.py                 # Game main script
├── config.py              # Game configuration
├── sprites.py             # Game object classes
├── utils.py               # Utility functions
├── hand_detection/        # Hand detection module
│   ├── camera.py         # Camera handling
│   └── _detector.py      # Detector
└── assets/                # Game resources (fonts, images, sounds)
```

## Credit
The pygame code is based on the **GrandmaCan** Youtube tutorial.


## Notes
- Camera permission is required for hand detection
