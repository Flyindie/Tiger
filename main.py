import pygame
import numpy as np
import sys
import random
import math


# set window
pygame.init()
game_name = "Panzer"
window = pygame.display.set_mode((1520, 780))
pygame.display.set_caption(game_name)
icon = pygame.image.load("game_image/tiger.png")
pygame.display.set_icon(icon)

# สี
white = (255, 255, 255)
green = (0, 160, 10)
bright_green = (14, 178, 0)
dark_gray = (169, 169, 169)
bright_gray = (192, 192, 192)
black = (64, 64, 64)
red = (238, 51, 51)

# fps
clock = pygame.time.Clock()
FPS = 144


def button(msg, collor, x, y, w, h, ic, ac, action=None):
    mouse = pygame.mouse.get_pos()
    click = pygame.mouse.get_pressed()

    if x+w > mouse[0] > x and y+h > mouse[1] > y:
        pygame.draw.rect(window, ac, (x, y, w, h))

        if click[0] == 1 and action != None:
            action()
    else:
        pygame.draw.rect(window, ic, (x, y, w, h))

    padx = x + (w / 2)
    pady = y + (h / 2)
    print_text(msg, collor, 20, padx, pady)


def print_text(msg, collor, size, x, y):
    font_text = pygame.font.Font("DM Taohu Regular.ttf", size)
    textsurf, textRect = text_objects(msg, font_text, collor)
    textRect.center = (x, y)
    window.blit(textsurf, textRect)


def text_objects(text, font, collor):
    textsurface = font.render(text, True, collor)
    return textsurface, textsurface.get_rect()


def player_move(p_move, heading, x, y):
    # คำนวนองศา
    heading_red = heading / 180 * np.pi

    # หน้าหลัง
    if pygame.key.get_pressed()[pygame.K_w]:
        y = y - p_move * np.cos(heading_red)
        x = x - p_move * np.sin(heading_red)
    if pygame.key.get_pressed()[pygame.K_s]:
        y = y + p_move * np.cos(heading_red)
        x = x + p_move * np.sin(heading_red)

    # ขอบแมพ
    wallbox = [0, 1460, 0, 700]
    if x < wallbox[0]:
        x = wallbox[0]
    elif x > wallbox[1]:
        x = wallbox[1]
    if y < wallbox[2]:
        y = wallbox[2]
    elif y > wallbox[3]:
        y = wallbox[3]

    # ซ้ายขวา
    if pygame.key.get_pressed()[pygame.K_s] and pygame.key.get_pressed()[pygame.K_a]:
        heading -= 1
    elif pygame.key.get_pressed()[pygame.K_a]:
        heading += 1

    if pygame.key.get_pressed()[pygame.K_s] and pygame.key.get_pressed()[pygame.K_d]:
        heading += 1
    elif pygame.key.get_pressed()[pygame.K_d]:
        heading -= 1

    # รีเซ็ทค่าองศา
    if heading > 180:
        heading -= 360
    elif heading < -180:
        heading += 360

    return x, y, heading


def turn_turret(turret, angle, rotation_speed):
    # หมุนป้อมปืน
    if pygame.key.get_pressed()[pygame.K_LEFT]:
        angle += rotation_speed
    if pygame.key.get_pressed()[pygame.K_RIGHT]:
        angle -= rotation_speed
    # รีเซ็ทค่าองศา
    if angle == 360:
        angle = 0
    elif angle == -360:
        angle = 0
    # หมุนรูป
    turning = pygame.transform.rotate(turret, angle)
    return turning, angle


def turn_body(body, angle):
    # หมุนตัวรถ
    turning = pygame.transform.rotate(body, angle)
    return turning


def bull_xy(ag, c_range, x, y, bul):
    # เสกกระสุน
    ag_red = ag / 180 * np.pi
    y = y - c_range * np.cos(ag_red)
    x = x - c_range * np.sin(ag_red)
    turn_bul = pygame.transform.rotate(bul, ag)

    return turn_bul, x, y, ag_red


def create_pjt(x, y, speed, ag, turn_image):
    projectile = {"x": x, "y": y, "speed": speed, "ag": ag, "img": turn_image}
    return projectile


def bullet_move(pjt_info):
    for r, pjt in enumerate(pjt_info):
        # กระสุนเคลื่อนที่
        pjt["x"] = pjt["x"] - pjt["speed"] * np.sin(pjt["ag"])
        pjt["y"] = pjt["y"] - pjt["speed"] * np.cos(pjt["ag"])

        # update กระสุน
        pjt_info.pop(r)
        pjt_info.insert(r, pjt)

        # ลบกระสุนที่ออกนอกแมพ
        if (pjt["x"] > 1520) or (pjt["x"] < -60):
            pjt_info.remove(pjt)
        elif (pjt["y"] > 780) or (pjt["y"] < -60):
            pjt_info.remove(pjt)

    return pjt_info


def reloading(state, clock, reloadtime):
    if state is False:
        clock += 1
        if clock == reloadtime:
            state = True
            clock = 0
    return state, clock


def center_unit(unit_info, b_w, b_h):
    output = []
    for unit in unit_info:
        int_x = int(unit["x"])
        int_y = int(unit["y"])
        output.append(unit["img"].get_rect(center=(int_x + b_w // 2, int_y + b_h // 2)))
    return output


def render_unit(unit_info, unit_center):
    for r, unit in enumerate(unit_info):
        window.blit(unit["img"], unit_center[r])


def summons_enemy(en_img, r, hp):
    # เสกศัตรู
    en_list = []
    for unit in range(r):
        x = random.randint(300, 1475)
        y = random.randint(0, 730)
        ag = random.randint(0, 360)
        hb = pygame.Rect(x + 34, y + 34, 30, 30)

        for check_xy in en_list:  # ป้องกันการเกิดซ้อนกัน
            while True:
                if check_xy["hit box"].colliderect(hb):
                    x = random.randint(300, 1475)
                    y = random.randint(0, 730)
                    hb = pygame.Rect(x + 34, y + 34, 30, 30)
                else:
                    break

        en_dic = {"x": x, "y": y, "img": en_img, "ag": ag, "state": False, "clock": 0, "hit box": hb, "hp": hp}
        en_list.append(en_dic)
    return en_list


def summons_rock(rock_img, r, enemy):
    # เสกหิน
    rock_list = []
    rock_center = []
    width, high = rock_img.get_size()
    print(width, high)
    for num in range(r):
        x = random.randint(300, 1480)
        y = random.randint(50, 735)
        hb = rock_img.get_rect(center=(x + width , y + high ))

        for check in enemy:  # ป้องกันการเกิดซ้อนกับป้อมปืน
            while True:
                if check["hit box"].colliderect(hb):
                    x = random.randint(300, 1480)
                    y = random.randint(50, 735)
                    hb = rock_img.get_rect(center=(x + width , y + high ))
                else:
                    break
        for check in rock_list:  # ป้องกันการเกิดซ้อนกับหิน
            while True:
                if check["hit box"].colliderect(hb):
                    x = random.randint(300, 1480)
                    y = random.randint(50, 735)
                    hb = rock_img.get_rect(center=(x + width , y + high ))
                else:
                    break

        rock_list.append({"img": rock_img, "x": x, "y": y, "hit box": hb})
        rock_center.append(hb)
    return rock_list, rock_center


def look_taget(en_info, p_x, p_y, turret, turn_sp, ammo):
    # ฟังก์ชั่นควบคุมบอท
    reloadtime = 144
    pjt_list = []
    cannon_check = False

    for r, enemy in enumerate(en_info):
        # หามุมยิงจริงๆ
        delta_x = enemy["x"] - p_x
        delta_y = enemy["y"] - p_y
        real_angle = math.degrees(math.atan2(delta_x, delta_y))

        if enemy["ag"] > 150 and real_angle < -140:
            enemy["ag"] -= 360
        elif enemy["ag"] < -150 and real_angle > 140:
            enemy["ag"] += 360

        # รีโหลดกระสุน
        enemy["state"], enemy["clock"] = reloading(enemy["state"], enemy["clock"], reloadtime)

        if real_angle - 1 <= enemy["ag"] <= real_angle + 1:
            if enemy["state"]:
                # บอทยิง
                enemy["state"] = False
                bullet_img, bullet_x, bullet_y, bullet_ag = bull_xy(enemy["ag"], 50, enemy["x"], enemy["y"], ammo)
                one_pjt = create_pjt(bullet_x, bullet_y, 2, bullet_ag, bullet_img)
                pjt_list.append(one_pjt)
                cannon_check = True

        # หันป้อมปืน
        elif enemy["ag"] > real_angle:
            enemy["ag"] -= turn_sp
        else:
            enemy["ag"] += turn_sp

        # จัดการข้อมูล
        enemy["img"] = pygame.transform.rotate(turret, enemy["ag"])
        en_info.pop(r)
        en_info.insert(r, enemy)

    return en_info, pjt_list, cannon_check


def hit_box(p_turret, enemys, bullets, p_pjt_info, pjt_en, en_pjt_info, rocks, player_hp):
    # กระสุนจากบอทโดนผู้เล่น
    for r, bullet in enumerate(pjt_en):
        if bullet.colliderect(p_turret):
            pjt_en.remove(bullet)
            en_pjt_info.pop(r)
            player_hp -= 1
        for rock in rocks:
            if bullet.colliderect(rock["hit box"]):
                pjt_en.remove(bullet)
                en_pjt_info.pop(r)
    # กระสุนจากผู้เล่นโดนบอท
    for b_unit, p_bullet in enumerate(bullets):
        for r, enemy in enumerate(enemys):
            if p_bullet.colliderect(enemy["hit box"]):
                bullets.remove(p_bullet)
                p_pjt_info.pop(b_unit)
                enemy["hp"] -= 1
                enemys.pop(r)
                enemys.insert(r, enemy)

        for rock in rocks:
            if p_bullet.colliderect(rock["hit box"]):
                bullets.remove(p_bullet)
                p_pjt_info.pop(b_unit)

    return pjt_en, en_pjt_info, bullets, p_pjt_info, player_hp, enemys


def wall(player, x, y, rocks, save_xy):
    for rock in rocks:
        if rock["hit box"].colliderect(player):

            x = save_xy[0]
            y = save_xy[1]

    return x, y

#def wall(player, x, y, rocks, save_xy):
    for rock in rocks:
        if rock["hit box"].colliderect(player):
            min_x, min_y = rock["hit box"].topleft
            max_x, max_y = rock["hit box"].bottomright

            min_x -= 50
            max_x -= 50
            min_y -= 50
            max_y -= 50

            if min_x < x < min_x + 1:
                x = save_xy[0]
            elif max_x - 1 < x < max_x:
                x = save_xy[0]
            if min_y < y < min_y + 1:
                y = save_xy[1]
            elif max_y - 1 < y < max_y:
                y = save_xy[1]

    return x, y


def accident(player, player_hp, enemys):
    for enemy in enemys:
        if player.colliderect(enemy["hit box"]):
            player_hp -= enemy["hp"]
            enemy["hp"] -= player_hp

    return player_hp


# ลบอะไรก็ตามที่ hp หมด
def death_check(enemys_info, player_hp):
    if player_hp <= 0:
        player_death()
    for enemy in enemys_info:
        if enemy["hp"] <= 0:
            enemys_info.remove(enemy)


def player_death():

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                Quit_game()
        print_text("YOU ARE DEATH", black, 100, 770, 100)
        button("RE TRY", white, 700, 260, 150, 50, green, bright_green, main_loop)
        button("EXIT", white, 700, 460, 150, 50, dark_gray, bright_gray, Quit_game)

        pygame.display.update()

def Quit_game():
    pygame.quit()
    sys.exit()


def intro():

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                Quit_game()

        # ชื่อเกม
        print_text(game_name, white, 100, 770, 100)
        # ปุ่ม
        button("START", white, 700, 260, 150, 50, green, bright_green, main_loop)
        button("EXIT", white, 700, 460, 150, 50, green, bright_green, Quit_game)

        pygame.display.update()


def main_loop():

    # ตั้งค่าplayer
    turret = pygame.image.load("game_image/n_turned.png")
    player_body = pygame.image.load("game_image/n_co_body.png")
    hp = 10
    turret_w, turret_h = turret.get_size()
    player_x, player_y = 100, 390
    heading = 0
    angle = 0
    move = 1
    rotation_speed = 2
    p_cannon_r = 50
    reload = True
    reloadtime = 144
    reloadclock = 0

    # กระสุน
    bullet = pygame.image.load("game_image/n_bullet.png")
    shoot_bt = pygame.K_SPACE
    projectiles = []
    speed_bullet = 3

    # enemy
    en_turret = pygame.image.load("game_image/en_turned.png")
    en_w, en_h = en_turret.get_size()
    en_turret_sp = 0.5
    all_en = 5
    enemy_hp = 2
    enemys = summons_enemy(en_turret, all_en, enemy_hp)
    en_pjts = []

    # หิน
    rock = pygame.image.load("game_image/rock2.png")
    all_rock = 5
    the_rock, rect_rock = summons_rock(rock, all_rock, enemys)

    global pause

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                Quit_game()
            if event.type == pygame.KEYDOWN:
                # pause
                if event.key == pygame.K_ESCAPE:
                    pause = True
                    paused()
                # ยิง
                if event.key == shoot_bt and reload:
                    reload = False
                    turn_bull, b_x, b_y, bullet_ag = bull_xy(angle, p_cannon_r, player_x, player_y, bullet)
                    projectile = create_pjt(b_x, b_y, speed_bullet, bullet_ag, turn_bull)
                    projectiles.append(projectile)

        save_player_xy = (player_x, player_y)

        # ฟังก์ชั่นควบคุมรถถัง
        player_x, player_y, heading = player_move(move, heading, player_x, player_y)
        turning, angle = turn_turret(turret, angle, rotation_speed)
        tb = turn_body(player_body, heading)

        center_px = player_x + turret_w // 2
        center_py = player_y + turret_h // 2

        # โหลดกระสุน
        reload, reloadclock = reloading(reload, reloadclock, reloadtime)

        # bot เล็ง
        enemys, en_pjt, ammo_check = look_taget(enemys, player_x, player_y, en_turret, en_turret_sp, bullet)

        # ฟังก์ชั่นเคลื่อนที่กระสุน
        if ammo_check:
            en_pjts += en_pjt
        en_pjts = bullet_move(en_pjts)
        projectiles = bullet_move(projectiles)

        # พิกัด player
        rect_body = tb.get_rect(center=(center_px, center_py))
        rect_turret = turning.get_rect(center=(center_px, center_py))

        # พิกัด ศัตรู
        rect_enemy = center_unit(enemys, en_w, en_h)

        # พืกัดกระสุน
        rect_bullet = center_unit(projectiles, turret_w, turret_h)
        rect_enb = center_unit(en_pjts, turret_w, turret_h)

        # hit box
        player_hit_box = pygame.Rect(center_px - 15, center_py - 15, 30, 30)
        player_x, player_y = wall(player_hit_box, player_x, player_y, the_rock, save_player_xy)
        hp = accident(player_hit_box, hp, enemys)
        rect_enb, en_pjts, rect_bullet, projectiles, hp, enemys = hit_box(player_hit_box, enemys, rect_bullet, projectiles, rect_enb, en_pjts, the_rock, hp)

        # render
        window.fill("white")
        window.blit(tb, rect_body.topleft)
        render_unit(projectiles, rect_bullet)
        render_unit(en_pjts, rect_enb)
        window.blit(turning, rect_turret.topleft)
        render_unit(enemys, rect_enemy)
        render_unit(the_rock, rect_rock)

        # text/hp bar
        print_text("HP", black, 25, 40, 40)
        hp_bar = hp * 20
        pygame.draw.rect(window, red, (70, 35, hp_bar, 20))

        # hp หมด
        death_check(enemys, hp)

        # ชนะ
        if len(enemys) == 0:
            winner()

        clock.tick(FPS)
        pygame.display.update()


def paused():
    # เรื่มหยุดเกม
    pygame.mixer.music.pause()
    print_text("Paused", black, 100, 770, 100)

    while pause:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                Quit_game()

        button("BACK TO GAME", white, 700, 260, 150, 50, green, bright_green, unpause)
        button("RE TRY", white, 700, 360, 150, 50, green, bright_green, main_loop)
        button("EXIT", white, 700, 460, 150, 50, dark_gray, bright_gray, Quit_game)

        clock.tick(FPS)
        pygame.display.update()


def unpause():
    # เล่นเกมต่อ
    global pause
    pygame.mixer.music.unpause()
    pause = False


def winner():
    print_text("You are win", black, 100, 770, 100)
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                Quit_game()
        button("RE TRY", white, 700, 360, 150, 50, green, bright_green, main_loop)
        button("EXIT", white, 700, 460, 150, 50, dark_gray, bright_gray, Quit_game)

        pygame.display.update()


intro()