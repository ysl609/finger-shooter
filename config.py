import os

FPS = 40
WIDTH, HEIGHT = 500, 600

# colors (RGB)
DARKGREY = (28,28,28)  
WHITESMOKE = (245,245,245)
GREEN = (0,255,0)
RED = (205,0,0)
GOLD = (255,215,0)
BLACK = (0,0,0)

# window positions
GAME_WIN_X, GAME_WIN_Y = 670, 150
HAND_WIN_X, HAND_WIN_Y = 0, 100
CAM_WIN_X, CAM_WIN_Y = 250, 500

# camera settings
WITH_OPENCV = True
CAM_ID = 0  # default camera
CAM_WINDOW_W, CAM_WINDOW_H = 640, 360
HAND_SENSITIVITY = 0.5  # range 0-1, lower = less sensitive
HAND_AREA_W, HAND_AREA_H = 500, 250  # hint box range 
HAND_AREA_X1, HAND_AREA_Y1 = 60, 60

LEVELUP_SCORE = 5000
BANNER_LIFE = FPS*2  # in frames, timer for 'LEVEL UP' text

PLAYER_LIVES = 3
PLAYER_HEALTH = 100
HEALTH_BAR_LENGTH = 100
HEALTH_BAR_HEIGHT = 10
INITIAL_ROCKS_NUM = 8

# paths
MAIN_DIR = os.path.dirname(os.path.abspath(__file__)) 
IMG_DIR = os.path.join(MAIN_DIR, "assets/img")
SOUND_DIR = os.path.join(MAIN_DIR, "assets/sound")
FONT_DIR = os.path.join(MAIN_DIR, "assets/font")

HIGH_SCORE_FILE = "highscore.txt"

