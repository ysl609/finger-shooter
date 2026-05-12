import numpy as np
import pygame
import random
import os
from hand_detection.camera import CameraStream
from sprites import Player, Rock, Bullet, Explosion, Power
from config import *
from utils import load_high_score, save_high_score, load_image, resize_image, load_sound


def draw_text(surf, text, size, x, y, color):
    font = pygame.font.Font(font_path, size)
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect()
    text_rect.centerx = x
    text_rect.top = y
    surf.blit(text_surface, text_rect)

def draw_health(surf, hp, x, y):
    if hp < 0:
        hp = 0
    fill = (hp/100)*HEALTH_BAR_LENGTH
    fill_rect = pygame.Rect(x,y, fill, HEALTH_BAR_HEIGHT)
    outline_rect = pygame.Rect(x,y, HEALTH_BAR_LENGTH, HEALTH_BAR_HEIGHT)
    if fill < 30:
        pygame.draw.rect(surf, RED, fill_rect)
    else:
        pygame.draw.rect(surf, GREEN, fill_rect)
    pygame.draw.rect(surf, WHITESMOKE, outline_rect, width=2) 

def draw_lives(surf, lives, img, x, y):
    for i in range(lives):
        img_rect = img.get_rect()
        img_rect.x = x + 20*i
        img_rect.y = y
        surf.blit(img, img_rect)


if __name__ == "__main__":
    # set up pygame window position
    os.environ['SDL_VIDEO_WINDOW_POS'] = f"{GAME_WIN_X}, {GAME_WIN_Y}"

    pygame.init()
    pygame.mixer.init() 
    screen = pygame.display.set_mode((WIDTH,HEIGHT))
    pygame.display.set_caption("Finger Shooter")
    clock = pygame.time.Clock()

    background_img = load_image("background.png", False)
    Player.img = load_image("player.png", False, -1)
    Bullet.img = load_image("bullet.png", False, -1, scale=0.3)
    Power.imgs['shield'] = load_image("shield.png")
    Power.imgs['gun'] = load_image("gun.png")
    # set icon
    player_mini_img = resize_image(Player.img, (67*0.3, 76*0.3))
    pygame.display.set_icon(player_mini_img)

    for i in range(2):
        rock_img = load_image(f"rock{i}.png", False, -1)
        Rock.imgs.append(rock_img)
        Rock.imgs.append(resize_image(rock_img, (67 * 0.7, 67 * 0.7)))
        Rock.imgs.append(resize_image(rock_img, (67 * 0.5, 67 * 0.5)))

    for i in range(9):
        expl_img = load_image(f"expl{i}.png")
        Explosion.anim["large"].append(resize_image(expl_img, (75,75)))
        Explosion.anim["small"].append(resize_image(expl_img, (30,30)))
        player_expl_img = load_image(f"player_expl{i}.png")
        Explosion.anim["player"].append(player_expl_img)

    shoot_sound = load_sound("shoot.wav")
    shield_sound = load_sound("pow0.wav")
    gun_sound = load_sound("pow1.wav")
    death_sound = load_sound("rumble.ogg")
    expl_sounds = [
        load_sound("expl0.wav"),
        load_sound("expl1.wav")
    ]
    hit_sound = load_sound("get_hit.ogg")

    if pygame.mixer:
        pygame.mixer.music.load(os.path.join(SOUND_DIR, "background.wav"))
        pygame.mixer.music.set_volume(0.8)
        pygame.mixer.music.play(-1)  # infinite loop

    font_path = os.path.join(FONT_DIR, "ByteBounce.ttf")

    high_score = load_high_score()
    
    def main_menu():
        screen.blit(background_img, (0, 0))
        draw_text(screen, "FINGER", 140, WIDTH/2, HEIGHT/4-60, GOLD)
        draw_text(screen, "SHOOTER", 140, WIDTH/2, HEIGHT/4+10, GOLD)
        if WITH_OPENCV:
            draw_text(screen, "Right: WAVE TO MOVE", 34, WIDTH/2, HEIGHT*2/3-40, 
                      WHITESMOKE) 
            draw_text(screen, "Left: (index up/down) TO SHOOT", 34, WIDTH/2, HEIGHT*2/3-10, 
                      WHITESMOKE)  # ☝🏾<->✊🏾
            draw_text(screen, "WAVE RIGHT HAND TO START", 28, WIDTH/2, HEIGHT*4/5-20, GREEN)
            draw_text(screen, "[q] to quit", 24, WIDTH/2, HEIGHT*4/5+20, WHITESMOKE)
        else:
            draw_text(screen, "<- -> TO MOVE", 36, WIDTH/2, HEIGHT*2/3-40, WHITESMOKE)
            draw_text(screen, "[space] TO SHOOT", 36, WIDTH/2, HEIGHT*2/3-10, WHITESMOKE)
            draw_text(screen, "PRESS ANY KEY TO START", 30, WIDTH/2, HEIGHT*4/5, GOLD)
        pygame.display.update() 

        event_check()

    def gameover_screen():
        screen.blit(background_img, (0, 0))
        draw_text(screen, "GAME OVER", 114, WIDTH/2, HEIGHT/4, RED)
        draw_text(screen, f"SCORE {str(score)}", 64, WIDTH/2, HEIGHT/3+50, GOLD)
        draw_text(screen, f"HIGH SCORE {str(high_score)}", 44, WIDTH/2, HEIGHT/3+100, GOLD)
        if WITH_OPENCV:
            draw_text(screen, "WAVE RIGHT HAND TO RESTART", 24, WIDTH/2, HEIGHT*4/5-20, GREEN)
            draw_text(screen, "[q] to quit", 24, WIDTH/2, HEIGHT*4/5+20, WHITESMOKE)
        else:
            draw_text(screen, "PRESS ANY KEY", 30, WIDTH/2, HEIGHT*4/5-30, WHITESMOKE)
            draw_text(screen, "TO RESTART", 30, WIDTH/2, HEIGHT*4/5, WHITESMOKE)
        pygame.display.update()  

        event_check()
    
    def event_check():
        waiting = True
        wave_cnt = 0
        wave_threshold = int(FPS * 0.5)
        
        while waiting:
            if WITH_OPENCV and not camera.p.is_alive():
                print('Camera process stopped, closing game...')
                camera.terminate()
                pygame.quit()
                quit()
            
            clock.tick(FPS)
            
            # wave to start
            if WITH_OPENCV:
                if not q.empty():
                    hands = q.get_nowait()
                    for h in hands:
                        if h['type'] == 'Right':
                            fingers = h.get('fingers', [])
                            hand_open = (fingers.count(1) >= 4)
                            
                            if hand_open:
                                wave_cnt += 1
                                if wave_cnt >= wave_threshold:
                                    print(f"Wave detected! Starting game...")
                                    waiting = False
                            else:
                                wave_cnt = 0 
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()  
                    if WITH_OPENCV:
                        camera.terminate()
                    quit() 
                elif event.type == pygame.KEYUP: 
                    waiting = False

    def new_rock():
        r = Rock()
        all_sprites.add(r)
        rocks.add(r)
    
    
    def handle_hand_input(queue, player_obj) -> None:
        if not queue.empty():
            hands = queue.get_nowait() 
            for h in hands:
                player_obj.process_hand_gesture(h)
                if player.firing:
                    shoot_sound.play()
                    shoot_sound.set_volume(0.7)
                    player.firing = False

    if WITH_OPENCV:
        camera = CameraStream()
        q = camera.queue
        start_event = camera.start_event
        camera.start()
    
    """
    game loop
    """
    menu_display = True
    gameover = False
    running = True

    while running:
        # set FPS
        clock.tick(FPS) 

        if menu_display:
            if WITH_OPENCV:
                start_event.set()
            main_menu()
            menu_display = False
            
            all_sprites = pygame.sprite.Group()
            bullets = pygame.sprite.Group()
            powers = pygame.sprite.Group() 
            player = Player(all_sprites, bullets)
            all_sprites.add(player)
            rocks = pygame.sprite.Group()
            for _ in range(INITIAL_ROCKS_NUM):
                new_rock()
            score = 0
            level = 1
            banner_cnt = 0  

        if player.lives == 0 and not (death_expl.alive()):
            if score > high_score:
                high_score = score
                save_high_score(high_score)
            gameover = True

        if gameover:
            gameover_screen()
            gameover = False
            
            all_sprites.empty()
            rocks.empty()
            for _ in range(INITIAL_ROCKS_NUM):
                new_rock()
            player = Player(all_sprites, bullets)
            all_sprites.add(player)
            score = 0
            level = 1
            banner_cnt = 0

        """
        player input
        """
        if WITH_OPENCV:
            handle_hand_input(queue=q, player_obj=player)
            if not camera.p.is_alive():
                print('Camera process stopped, closing game...')
                running = False

        for event in pygame.event.get(): 
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q:
                    running = False
                elif event.key == pygame.K_SPACE:  
                    player.shoot()
                    shoot_sound.play()
                    shoot_sound.set_volume(0.7)

        """
        game update/logic
        """
        all_sprites.update() 

        ### collision check
        hits = pygame.sprite.groupcollide(rocks, bullets, dokilla=True, dokillb=True)  
        for hit in hits:
            random.choice(expl_sounds).play()
            score += hit.radius  
            expl = Explosion(hit.rect.center, "large")
            all_sprites.add(expl)
            if random.random() > 0.97: 
                pow = Power(hit.rect.center) 
                all_sprites.add(pow)
                powers.add(pow)
            new_rock()  

        hits = pygame.sprite.spritecollide(player, rocks, dokill=True,   
                                           collided=pygame.sprite.collide_circle)  
        for hit in hits:
            hit_sound.play() 
            new_rock() 
            player.health -= hit.radius  
            expl = Explosion(hit.rect.center, "small")
            all_sprites.add(expl)
            if player.health <= 0:
                death_expl = Explosion(player.rect.center, "player")
                all_sprites.add(death_expl)
                death_sound.play()
                player.lives -= 1
                player.health = 100
                player.hide() 

        hits = pygame.sprite.spritecollide(player, powers, dokill=True)
        for hit in hits:
            if hit.type == 'shield':
                player.health += 20
                if player.health > 100:
                    player.health = 100
                shield_sound.play()
            elif hit.type == 'gun':
                player.gunup()
                gun_sound.play()

        if score > LEVELUP_SCORE:
            level = 2
            for r in rocks:
                r.update(level)

        """
        window display
        """
        screen.fill(DARKGREY)  
        screen.blit(background_img, (0,0))
        all_sprites.draw(screen)
        draw_text(surf=screen, text=str(score), size=32, x=WIDTH/2, y=9, color=GOLD)
        if level > 1 and banner_cnt < BANNER_LIFE:
            draw_text(screen, "LEVEL UP", 48, WIDTH/2, HEIGHT/2-20, color=GOLD)
            banner_cnt += 1
        draw_health(screen, player.health, WIDTH-110, 15)
        draw_lives(screen, player.lives, player_mini_img, 15, 15)
        pygame.display.update()

    camera.terminate() 
    pygame.quit()