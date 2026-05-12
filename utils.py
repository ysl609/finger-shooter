import os
from config import *
import pygame

def load_image(name, has_alpha=True, colorkey=None, scale=1):
    fullname = os.path.join(IMG_DIR, name)
    image = pygame.image.load(fullname)
    if has_alpha:
        image = image.convert_alpha()  
    else:
        image = image.convert()
    size = image.get_size()
    size = (size[0]*scale, size[1]*scale)
    image = pygame.transform.scale(image, size)
    if colorkey is not None:
        if colorkey == -1:
            colorkey = image.get_at((0, 0))  # detect background color from (0,0)
        image.set_colorkey(colorkey, pygame.RLEACCEL)
    return image

def resize_image(img, size: tuple):
    return pygame.transform.scale(img, size)

def load_sound(name):
    # pygame can be compiled without mixer
    if not pygame.mixer:
        return None
    fullname = os.path.join(SOUND_DIR, name)
    sound = pygame.mixer.Sound(fullname)
    return sound

def load_high_score():
    if os.path.exists(HIGH_SCORE_FILE):
        with open(HIGH_SCORE_FILE, "r") as f:
            return int(f.read().strip() or 0)
    return -1

def save_high_score(score):
    with open(HIGH_SCORE_FILE, "w") as f:
        f.write(str(score))