"""
Game sprite classes: Player, Rock, Bullet, Explosion, Power
"""
import pygame
import random
import numpy as np
from config import *
from utils import load_image, resize_image

class Player(pygame.sprite.Sprite):
    img: list[pygame.Surface] = None

    def __init__(self, all_sprites, bullet_group):
        super().__init__()
        self.image = self.img
        self.image = resize_image(self.image, (67*0.6, 76*0.6))
        self.rect = self.image.get_rect()
        self.radius = 20
        self.rect.centerx = WIDTH/2
        self.rect.bottom = HEIGHT-10
        self.speedx = 8
        self.health = PLAYER_HEALTH
        self.lives = PLAYER_LIVES
        self.hidden = False 
        self.hide_time = 0
        self.gun = 1
        self.gun_time = 0
        self.firing = False 
        self.p_cx = None  # previous hand center x
        self.last_update = pygame.time.get_ticks()

        self.all_sprites = all_sprites
        self.bullets = bullet_group

    def update(self):
        now = pygame.time.get_ticks()
        if self.gun > 1 and (now - self.gun_time) > 5000:
            self.gun -= 1
            self.gun_time = now

        if self.hidden and (now - self.hide_time) > 1000:
            self.hidden = False
            self.rect.centerx = WIDTH / 2
            self.rect.bottom = HEIGHT - 10

        self._move_by_keyboard()  # alternative

        if self.rect.right > WIDTH:
            self.rect.right = WIDTH
        if self.rect.left < 0:
            self.rect.left = 0

    def _move_by_keyboard(self):
        key_pressed = pygame.key.get_pressed()
        if key_pressed[pygame.K_RIGHT]:
            self.rect.x += self.speedx
        if key_pressed[pygame.K_LEFT]:
            self.rect.x -= self.speedx

    def _move_by_hand(self, hand_center):
        cx = hand_center[0]
        cx_interp = np.interp(cx, (0, CAM_WINDOW_W), (0, WIDTH))
        if self.p_cx is None:
            self.p_cx = cx_interp
        else:
            x_moved = (cx_interp - self.p_cx) * HAND_SENSITIVITY
            self.rect.centerx += x_moved

    def process_hand_gesture(self, hand):
        type = hand['type']
        center = hand['center']
        gesture = hand['gesture']
        if type == "Right" and gesture == 'open':
            self._move_by_hand(center)
        elif type == "Left" and gesture == 'bowing':
            self.shoot()
            self.firing = True

    def shoot(self):
        if not self.hidden:
            if self.gun == 1:
                bullet = Bullet(self.rect.centerx, self.rect.top)
                self.all_sprites.add(bullet)
                self.bullets.add(bullet)
            elif self.gun >= 2:
                bullet1 = Bullet(self.rect.left, self.rect.centery)
                bullet2 = Bullet(self.rect.right, self.rect.centery)
                self.all_sprites.add(bullet1)
                self.all_sprites.add(bullet2)
                self.bullets.add(bullet1)
                self.bullets.add(bullet2)

    def hide(self):
        self.hidden = True
        self.hide_time = pygame.time.get_ticks()
        self.rect.center = (WIDTH/2, HEIGHT+500)

    def gunup(self):
        self.gun += 1
        self.gun_time = pygame.time.get_ticks()


class Rock(pygame.sprite.Sprite):
    imgs: list[pygame.Surface] = []

    def __init__(self):
        super().__init__()
        self.image_orig = random.choice(self.imgs)
        self.image = self.image_orig.copy()
        self.rect = self.image.get_rect()
        self.radius = int(self.rect.width*0.85/2)
        
        self.rect.x = random.randrange(0, WIDTH-self.rect.width)
        self.rect.y = random.randrange(-180, -100)
        self.speedy = random.randrange(2,10)
        self.speedx = random.randrange(-3, 3)
        self.total_degree = 0
        self.rot_degree = random.randrange(-3, 3)

    def rotate(self):
        self.total_degree += self.rot_degree
        self.total_degree = (self.total_degree % 360)
        self.image = pygame.transform.rotate(self.image_orig, self.total_degree)
        center = self.rect.center
        self.rect = self.image.get_rect()
        self.rect.center = center

    def update(self, level=1):
        self.rotate()
        self.rect.y += (self.speedy*level)  # speed increases with level
        self.rect.x += self.speedx
        if self.rect.bottom > HEIGHT or self.rect.left > WIDTH or self.rect.right < 0:
            self.rect.x = random.randrange(0, WIDTH - self.rect.width)
            self.rect.y = random.randrange(-180, -100)
            self.speedy = random.randrange(2, 10)
            self.speedx = random.randrange(-3, 3)


class Bullet(pygame.sprite.Sprite):
    img: list[pygame.Surface] = None

    def __init__(self, x, y):
        super().__init__()
        self.image = self.img
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y
        self.speedy = -10 

    def update(self):
        self.rect.y += self.speedy
        if self.rect.bottom < 0:
            self.kill()

class Explosion(pygame.sprite.Sprite):
    anim: dict[pygame.Surface] = {}
    anim["large"] = []
    anim["small"] = []
    anim["player"] = []

    def __init__(self, center, scale):
        super().__init__()
        self.scale = scale 
        self.image = self.anim[self.scale][0]
        self.rect = self.image.get_rect()
        self.rect.center = center
        self.frame = 0
        self.last_update = pygame.time.get_ticks()
        self.frame_rate = 50  # animation frame rate (ms)

    def update(self):
        now = pygame.time.get_ticks()
        if (now - self.last_update) > self.frame_rate:
            self.last_update = now
            self.frame += 1
            if self.frame == len(self.anim[self.scale]):
                self.kill()
            else:
                self.image = self.anim[self.scale][self.frame]
                center = self.rect.center
                self.rect = self.image.get_rect()
                self.rect.center = center

class Power(pygame.sprite.Sprite):
    imgs: dict[pygame.Surface] = {}

    def __init__(self, center):
        super().__init__()
        self.type = random.choice(['shield', 'gun'])
        self.image = self.imgs[self.type]
        self.rect = self.image.get_rect()
        self.rect.center = center
        self.speedy = 3

    def update(self):
        self.rect.y += self.speedy
        if self.rect.top > HEIGHT:
            self.kill()
