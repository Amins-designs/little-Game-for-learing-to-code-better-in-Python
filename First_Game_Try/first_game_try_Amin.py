import math
import os
import random
import pygame
pygame.init()



# ==============================================================================
# Windowsettings (Fullscreen angepasst an jeden Bildschirm)
# ==============================================================================

is_fullscreen = True
pygame.display.set_caption(" Treasure Crawler")


def get_screen_size():
    if hasattr(pygame.display, "get_desktop_sizes"):
        sizes = pygame.display.get_desktop_sizes()
        if sizes:
            return sizes[0]
    info = pygame.display.Info()
    if info.current_w > 0 and info.current_h > 0:
        return (info.current_w, info.current_h)
    return (1280, 720)


base_dir = os.path.dirname(os.path.abspath(__file__))


def load_scaled_image(filename, size, convert_mode="alpha"):
    path = os.path.join(base_dir, filename)
    if not os.path.exists(path):
        print(f"Hinweis: {filename} nicht gefunden unter:", path)
        return None
    raw = pygame.image.load(path)
    if convert_mode == "none":
        surf = raw
    elif convert_mode == "opaque":
        surf = raw.convert()
    else:
        surf = raw.convert_alpha()
    return pygame.transform.smoothscale(surf, size)


icon_path = os.path.join(base_dir, "heart.png")
if os.path.exists(icon_path):
    pygame.display.set_icon(pygame.image.load(icon_path))



# ==============================================================================
# Varibles
# ==============================================================================

firstgamestart = False
needmainmenu = True
timeleft = 0
timeover = False
run = True
impuls = False
while_counter = 0
start_ticks = 0
settingsmenu = False

# Chest / Stein-Hindernisse Variablen
chestboxes = []
max_chests = 12
chest_spawn_chance = 1.0
chest_spawn_interval = 1000
last_chest_roll = 0
chest_size = 50
chest_collision = False
opennextchest = False
was_colliding = False
chest_collision_ended = False
last_chest_touch_time = 0
chest_untouch_cooldown = 250
displaypickupKey = False

# Einsammelbare Chests Variablen
pickupchests = []
max_pickupchests = 7
pickupchest_spawn_chance = 1.0
pickupchest_spawn_interval = 2500
last_pickupchest_roll = 0
pickupchest_size = 42
collected_chests = 0

# Heilungstraenke Variablen (hier nur den Dateinamen eintragen)
potion_bild_datei = "Potion.png"
healing_potions = []
max_healing_potions = 3
potion_spawn_chance = 1.25
potion_spawn_interval = 4000
last_potion_roll = 0
potion_size = 36

# Gegner Variablen (leicht einstellbar)
enemy_bild_datei = "Enemie1.png"
enemies = []
enemy_count = 12
enemy_size = 40

enemy_step_interval = 6       # 1 = schnell, 2 = mittel, 3-4 = mild/langsam
enemy_move_counter = 0
enemy_chase_radius = 500      # Verfolgungsradius in Pixeln
enemy_dir_interval = 2000     # Richtungswechsel beim Wandern (ms)
enemy_pause_chance = 0.35     # Chance auf kurze Pause beim Wandern (0.0 - 1.0)
enemy_avoid_duration = 650    # Dauer des Ausweichens an Steinen (ms)

last_enemy_hit_time = 0
enemy_hit_cooldown = 1000     # Schaden-Cooldown in ms

# Player Variablen
playertookdamag = False
damage_flash_until = 0
damage_flash_duration = 500
healin_flash_until = 0
healing_flash_duration = 500
playerdied = False
Points = 0
lives = 4
tookhealing = False

currentlvl = 1



# ==============================================================================
# Objects & Layout (dynamisch an Bildschirmgröße angepasst)
# ==============================================================================

bg_surf = None
menu_bg_surf = None
quit_symbole_surf = None
heartbild_surf = None
playerbild_surf = None
chestbild_surf = None
pickupchest_surf = None
chest_counter_surf = None
potion_bild_surf = None
enemy_bild_surf = None

Gametitelbox = pygame.Rect(0, 0, 500, 120)
startgamebox = pygame.Rect(0, 0, 220, 55)
settinmainmenubox = pygame.Rect(0, 0, 220, 55)
mainmenu_quit_box = pygame.Rect(0, 0, 55, 55)

timerbox = pygame.Rect(0, 0, 120, 50)
heartbackbox = pygame.Rect(0, 0, 210, 50)
heartbox1 = pygame.Rect(0, 0, 40, 40)
heartbox2 = pygame.Rect(0, 0, 40, 40)
heartbox3 = pygame.Rect(0, 0, 40, 40)
heartbox4 = pygame.Rect(0, 0, 40, 40)

player = pygame.Rect(0, 0, 50, 50)
pickup_key_box = pygame.Rect(0, 0, 28, 28)

Gameoverbox = pygame.Rect(0, 0, 420, 130)
retry_box = pygame.Rect(0, 0, 210, 50)
setting_box = pygame.Rect(0, 0, 210, 50)
quit_box = pygame.Rect(0, 0, 210, 50)

settingsmenubox = pygame.Rect(0, 0, 560, 430)
savesettingsbox = pygame.Rect(0, 0, 210, 50)
cancelsettingsbox = pygame.Rect(0, 0, 210, 50)

slider_bar = pygame.Rect(0, 0, 320, 8)
slider_knob = pygame.Rect(0, 0, 20, 30)
min_value = 15
max_value = 1
current_value = 4
dragging = False

slider_bar2 = pygame.Rect(0, 0, 320, 8)
slider_knob2 = pygame.Rect(0, 0, 20, 30)
min_value2 = 15
max_value2 = 1
current_value2 = 15
dragging2 = False


def rebuild_layout_and_assets():
    global screen, bg_surf, menu_bg_surf, quit_symbole_surf, heartbild_surf
    global playerbild_surf, chestbild_surf, pickupchest_surf, chest_counter_surf
    global potion_bild_surf, enemy_bild_surf

    if is_fullscreen:
        fw, fh = get_screen_size()
        screen = pygame.display.set_mode((fw, fh), pygame.FULLSCREEN)
    else:
        screen = pygame.display.set_mode((960, 640))

    sw, sh = screen.get_size()

    bg_surf = load_scaled_image("ground2.jpg", (sw, sh), convert_mode="opaque")
    menu_bg_surf = load_scaled_image("mainmenu.jpg", (sw, sh), convert_mode="opaque")

    # HUD oben
    timerbox.size = (120, 50)
    timerbox.midtop = (sw // 2, 10)

    heartbackbox.size = (210, 50)
    heartbackbox.topleft = (25, 10)
    heartbox1.topleft = (heartbackbox.left + 10, heartbackbox.top + 5)
    heartbox2.topleft = (heartbackbox.left + 60, heartbackbox.top + 5)
    heartbox3.topleft = (heartbackbox.left + 110, heartbackbox.top + 5)
    heartbox4.topleft = (heartbackbox.left + 160, heartbackbox.top + 5)
    heartbild_surf = load_scaled_image("heart.png", (heartbox1.width, heartbox1.height))

    # Player mittig platzieren, falls noch uninitialisiert
    if player.x == 0 and player.y == 0:
        player.center = (sw // 2, sh // 2)
    playerbild_surf = load_scaled_image("player1.png", (player.width, player.height))

    # Hauptmenü relativ zum Bildschirm
    Gametitelbox.size = (min(520, int(sw * 0.6)), 120)
    Gametitelbox.center = (sw // 2, int(sh * 0.22))

    startgamebox.size = (220, 55)
    startgamebox.center = (sw // 2 - 130, int(sh * 0.5))

    settinmainmenubox.size = (220, 55)
    settinmainmenubox.center = (sw // 2 + 130, int(sh * 0.5))

    mainmenu_quit_box.size = (55, 55)
    mainmenu_quit_box.bottomright = (sw - 35, sh - 35)
    quit_symbole_surf = load_scaled_image("Quit symbole.png", (mainmenu_quit_box.width, mainmenu_quit_box.height))

    # Game Over relativ zum Bildschirm
    Gameoverbox.size = (420, 120)
    Gameoverbox.center = (sw // 2, int(sh * 0.22))

    retry_box.size = (210, 50)
    retry_box.center = (sw // 2 - 120, int(sh * 0.5))

    setting_box.size = (210, 50)
    setting_box.center = (sw // 2 + 120, int(sh * 0.5))

    quit_box.size = (210, 50)
    quit_box.center = (sw // 2, int(sh * 0.63))

    # Settings Menü relativ zum Bildschirm
    settingsmenubox.size = (min(580, sw - 60), min(430, sh - 80))
    settingsmenubox.center = (sw // 2, sh // 2 - 20)

    slider_bar.size = (min(320, settingsmenubox.width - 140), 8)
    slider_bar.topleft = (settingsmenubox.left + 40, settingsmenubox.top + 95)

    slider_bar2.size = (min(320, settingsmenubox.width - 140), 8)
    slider_bar2.topleft = (settingsmenubox.left + 40, settingsmenubox.top + 205)

    savesettingsbox.size = (210, 50)
    savesettingsbox.midtop = (settingsmenubox.centerx - 120, settingsmenubox.bottom + 18)

    cancelsettingsbox.size = (210, 50)
    cancelsettingsbox.midtop = (settingsmenubox.centerx + 120, settingsmenubox.bottom + 18)

    # Objekt-Sprites
    chestbild_surf = load_scaled_image("stone2.png", (chest_size, chest_size))
    pickupchest_surf = load_scaled_image("chest.png", (pickupchest_size, pickupchest_size))
    chest_counter_surf = load_scaled_image("chest.png", (32, 32))
    potion_bild_surf = load_scaled_image(potion_bild_datei, (potion_size, potion_size))
    enemy_bild_surf = load_scaled_image(enemy_bild_datei, (enemy_size, enemy_size))


def toggle_fullscreen():
    global is_fullscreen
    is_fullscreen = not is_fullscreen
    rebuild_layout_and_assets()


rebuild_layout_and_assets()



# ==============================================================================
# Timer & Fonts
# ==============================================================================

clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 36)
pickup_font = pygame.font.SysFont(None, 22)



# ==============================================================================
# User Settings
# ==============================================================================

Userspeed_setting = 4
starttimefaktor = 15
starttime = 16

if current_value2 == 1:
    starttime = 16
elif current_value2 >= 1:
    starttime = 16



# ==============================================================================
# DEF's
# ==============================================================================

def roundsucces():
    global timeover, timeleft, lives, currentlvl

    if timeover == True and timeleft == 0 and lives > 0:
        currentlvl += 1


def playpicktdrop():
    global lives, tookhealing, healin_flash_until, healing_flash_duration

    if tookhealing == True:
        lives += 1
        healin_flash_until = pygame.time.get_ticks() + healing_flash_duration
        tookhealing = False
    if lives > 4:
        lives = 4


def playerdamage():
    global playertookdamag, damage_flash_until, lives, playerdied, timeleft, timeover

    if playertookdamag == True:
        lives -= 1
        damage_flash_until = pygame.time.get_ticks() + damage_flash_duration
        playertookdamag = False

    if lives <= 0:
        lives = 0
        playerdied = True

    if playerdied == True:
        timeleft = 0
        timeover = True



# Chest / Stein-Hindernisse Logic

def update_chest():
    global last_chest_roll
    if needmainmenu == True or settingsmenu == True or timeover == True:
        return

    sw, sh = screen.get_size()
    max_x = max(0, sw - chest_size)
    max_y = max(0, sh - chest_size)
    while len(chestboxes) < max_chests:
        for _ in range(30):
            neue_box = pygame.Rect(
                random.randint(0, max_x),
                random.randint(0, max_y),
                chest_size,
                chest_size,
            )
            ueberschneidet_andere = any(neue_box.colliderect(box) for box in chestboxes)
            if (
                not neue_box.colliderect(timerbox)
                and not neue_box.colliderect(heartbackbox)
                and not neue_box.colliderect(player.inflate(70, 70))
                and not ueberschneidet_andere
            ):
                chestboxes.append(neue_box)
                break
        else:
            break
    last_chest_roll = pygame.time.get_ticks()


def update_pickup_chests():
    global last_pickupchest_roll
    if needmainmenu == True or settingsmenu == True or timeover == True:
        return

    sw, sh = screen.get_size()
    now = pygame.time.get_ticks()
    if now - last_pickupchest_roll >= pickupchest_spawn_interval:
        last_pickupchest_roll = now
        if len(pickupchests) < max_pickupchests and random.random() < pickupchest_spawn_chance:
            max_x = max(0, sw - pickupchest_size)
            max_y = max(0, sh - pickupchest_size)
            for _ in range(30):
                neue_chest = pygame.Rect(
                    random.randint(0, max_x),
                    random.randint(0, max_y),
                    pickupchest_size,
                    pickupchest_size,
                )
                ueberschneidet_stein = any(neue_chest.colliderect(box) for box in chestboxes)
                ueberschneidet_chest = any(neue_chest.colliderect(c) for c in pickupchests)
                ueberschneidet_potion = any(neue_chest.colliderect(p) for p in healing_potions)
                if (
                    not neue_chest.colliderect(timerbox)
                    and not neue_chest.colliderect(heartbackbox)
                    and not ueberschneidet_stein
                    and not ueberschneidet_chest
                    and not ueberschneidet_potion
                ):
                    pickupchests.append(neue_chest)
                    break


def collect_pickup_chests():
    global Points, collected_chests, pickupchests
    if needmainmenu == True or settingsmenu == True or timeover == True:
        return

    for chest in pickupchests[:]:
        if player.colliderect(chest):
            pickupchests.remove(chest)
            collected_chests += 1
            Points += 1


def update_healing_potions():
    global last_potion_roll
    if needmainmenu == True or settingsmenu == True or timeover == True:
        return

    sw, sh = screen.get_size()
    now = pygame.time.get_ticks()
    if now - last_potion_roll >= potion_spawn_interval:
        last_potion_roll = now
        if len(healing_potions) < max_healing_potions and random.random() < potion_spawn_chance:
            max_x = max(0, sw - potion_size)
            max_y = max(0, sh - potion_size)
            for _ in range(30):
                neue_potion = pygame.Rect(
                    random.randint(0, max_x),
                    random.randint(0, max_y),
                    potion_size,
                    potion_size,
                )
                ueberschneidet_stein = any(neue_potion.colliderect(box) for box in chestboxes)
                ueberschneidet_chest = any(neue_potion.colliderect(c) for c in pickupchests)
                ueberschneidet_potion = any(neue_potion.colliderect(p) for p in healing_potions)
                if (
                    not neue_potion.colliderect(timerbox)
                    and not neue_potion.colliderect(heartbackbox)
                    and not ueberschneidet_stein
                    and not ueberschneidet_chest
                    and not ueberschneidet_potion
                ):
                    healing_potions.append(neue_potion)
                    break


def collect_healing_potions():
    global healing_potions, tookhealing
    if needmainmenu == True or settingsmenu == True or timeover == True:
        return

    if lives >= 4:
        return

    for potion in healing_potions[:]:
        if player.colliderect(potion):
            healing_potions.remove(potion)
            tookhealing = True


def spawn_enemies():
    global enemies, last_enemy_hit_time, enemy_move_counter
    enemies.clear()
    last_enemy_hit_time = 0
    enemy_move_counter = 0

    sw, sh = screen.get_size()
    for _ in range(enemy_count):
        side = random.choice(["left", "right", "top", "bottom"])
        if side == "left":
            x = random.randint(-50, -enemy_size - 10)
            y = random.randint(70, max(70, sh - enemy_size - 20))
        elif side == "right":
            x = random.randint(sw + 10, sw + 50)
            y = random.randint(70, max(70, sh - enemy_size - 20))
        elif side == "top":
            x = random.randint(20, max(20, sw - enemy_size - 20))
            y = random.randint(-50, -enemy_size - 10)
        else:
            x = random.randint(20, max(20, sw - enemy_size - 20))
            y = random.randint(sh + 10, sh + 50)

        rect = pygame.Rect(x, y, enemy_size, enemy_size)
        enemies.append({
            "rect": rect,
            "dx": 0.0,
            "dy": 0.0,
            "last_dir_change": pygame.time.get_ticks(),
            "avoid_until": 0,
            "avoid_dx": 0.0,
            "avoid_dy": 0.0,
            "last_pos": rect.topleft,
        })


def update_enemies():
    if needmainmenu == True or settingsmenu == True or timeover == True:
        return

    sw, sh = screen.get_size()
    now = pygame.time.get_ticks()
    screen_rect = screen.get_rect()

    for enemy in enemies:
        rect = enemy["rect"]

        if not screen_rect.contains(rect) and (rect.right < 0 or rect.left > sw or rect.bottom < 0 or rect.top > sh):
            tx = (sw // 2) - rect.centerx
            ty = (sh // 2) - rect.centery
            dist = max(1.0, (tx * tx + ty * ty) ** 0.5)
            enemy["dx"] = tx / dist
            enemy["dy"] = ty / dist
        else:
            if now < enemy["avoid_until"]:
                enemy["dx"] = enemy["avoid_dx"]
                enemy["dy"] = enemy["avoid_dy"]
            else:
                tx = player.centerx - rect.centerx
                ty = player.centery - rect.centery
                dist = (tx * tx + ty * ty) ** 0.5

                if dist <= enemy_chase_radius and dist > 0:
                    enemy["dx"] = tx / dist
                    enemy["dy"] = ty / dist
                elif now - enemy["last_dir_change"] >= enemy_dir_interval:
                    enemy["last_dir_change"] = now
                    if random.random() < enemy_pause_chance:
                        enemy["dx"] = 0.0
                        enemy["dy"] = 0.0
                    else:
                        angle = random.uniform(0, 2 * math.pi)
                        enemy["dx"] = math.cos(angle)
                        enemy["dy"] = math.sin(angle)


def move_enemies():
    if needmainmenu == True or settingsmenu == True or timeover == True:
        return

    now = pygame.time.get_ticks()
    screen_rect = screen.get_rect()

    for enemy in enemies:
        rect = enemy["rect"]
        old_pos = rect.topleft

        step_x = int(round(enemy["dx"]))
        step_y = int(round(enemy["dy"]))

        rect.move_ip(step_x, 0)
        for box in chestboxes:
            if rect.colliderect(box):
                if rect.centerx < box.centerx:
                    rect.right = box.left
                else:
                    rect.left = box.right

        rect.move_ip(0, step_y)
        for box in chestboxes:
            if rect.colliderect(box):
                if rect.centery < box.centery:
                    rect.bottom = box.top
                else:
                    rect.top = box.bottom

        moved = abs(rect.left - old_pos[0]) + abs(rect.top - old_pos[1])
        if (abs(step_x) + abs(step_y)) > 0 and moved == 0 and now >= enemy["avoid_until"]:
            side_sign = random.choice([-1.0, 1.0])
            perp_x = -enemy["dy"] * side_sign
            perp_y = enemy["dx"] * side_sign
            length = max(0.001, (perp_x * perp_x + perp_y * perp_y) ** 0.5)
            enemy["avoid_dx"] = perp_x / length
            enemy["avoid_dy"] = perp_y / length
            enemy["avoid_until"] = now + enemy_avoid_duration

        if screen_rect.colliderect(rect):
            rect.clamp_ip(screen_rect)

        enemy["last_pos"] = rect.topleft


def check_enemy_player_collision():
    global playertookdamag, last_enemy_hit_time
    if needmainmenu == True or settingsmenu == True or timeover == True:
        return

    now = pygame.time.get_ticks()
    if now - last_enemy_hit_time < enemy_hit_cooldown:
        return

    for enemy in enemies:
        if player.colliderect(enemy["rect"]):
            playertookdamag = True
            last_enemy_hit_time = now
            break



# Reset Game -------------------------------------------------------------------

def reset_game():
    global timeover, Points, collected_chests, lives, start_ticks, impuls, while_counter, enemy_move_counter, last_chest_roll, last_pickupchest_roll, last_potion_roll
    global chest_collision, opennextchest, was_colliding, chest_collision_ended, last_chest_touch_time, displaypickupKey, playertookdamag, damage_flash_until, healin_flash_until, playerdied, tookhealing

    sw, sh = screen.get_size()
    timeover = False
    Points = 0
    collected_chests = 0
    lives = 4
    impuls = False
    while_counter = 0
    enemy_move_counter = 0
    playertookdamag = False
    damage_flash_until = 0
    healin_flash_until = 0
    playerdied = False
    tookhealing = False

    player.center = (sw // 2, sh // 2)
    start_ticks = pygame.time.get_ticks()

    # Chest / Stein / Trank / Gegner Reset & sofort Steine + Gegner platzieren
    chestboxes.clear()
    pickupchests.clear()
    healing_potions.clear()
    last_chest_roll = pygame.time.get_ticks()
    last_pickupchest_roll = pygame.time.get_ticks()
    last_potion_roll = pygame.time.get_ticks()
    chest_collision = False
    opennextchest = False
    was_colliding = False
    chest_collision_ended = False
    last_chest_touch_time = 0
    displaypickupKey = False
    update_chest()
    spawn_enemies()



# Update Timer -----------------------------------------------------------------

def update_timer():
    global timeleft, timeover
    if not timeover:
        elapsed_millisec = pygame.time.get_ticks() - start_ticks
        timeleft = (starttime * starttimefaktor) - (elapsed_millisec // 100)

    if timeleft <= 0:
        timeleft = 0
        timeover = True



# Player Movement ---------------------------------------------------------------

def move_player():
    global opennextchest

    if not timeover:
        key = pygame.key.get_pressed()

        # Left
        if key[pygame.K_a] or key[pygame.K_LEFT]:
            player.move_ip(-1, 0)

        # Right
        if key[pygame.K_d] or key[pygame.K_RIGHT]:
            player.move_ip(1, 0)

        # Up
        if key[pygame.K_w] or key[pygame.K_UP]:
            player.move_ip(0, -1)

        # Down
        if key[pygame.K_s] or key[pygame.K_DOWN]:
            player.move_ip(0, 1)



# Settings Slider Update ------------------------------------------------------

def update_slider():
    global current_value, current_value2
    mouse_x = pygame.mouse.get_pos()[0]

    if dragging and settingsmenu:
        clamped_x = max(slider_bar.left, min(mouse_x, slider_bar.right))
        ratio = (clamped_x - slider_bar.left) / max(1, slider_bar.width)
        current_value = int(round(min_value + ratio * (max_value - min_value)))

    step_width = slider_bar.width / max(1, abs(max_value - min_value))
    slider_knob.centerx = int(slider_bar.left + abs(current_value - min_value) * step_width)
    slider_knob.centery = slider_bar.centery

    if dragging2 and settingsmenu:
        clamped_x = max(slider_bar2.left, min(mouse_x, slider_bar2.right))
        ratio = (clamped_x - slider_bar2.left) / max(1, slider_bar2.width)
        current_value2 = int(round(min_value2 + ratio * (max_value2 - min_value2)))

    step_width2 = slider_bar2.width / max(1, abs(max_value2 - min_value2))
    slider_knob2.centerx = int(slider_bar2.left + abs(current_value2 - min_value2) * step_width2)
    slider_knob2.centery = slider_bar2.centery



# Collisions Checker -------------------------------------------------------

def check_collisions():
    global chest_collision, was_colliding, chest_collision_ended, last_chest_touch_time
    was_colliding = chest_collision
    raw_touch = False

    # Collision with wall
    screen_rect = screen.get_rect()
    player.clamp_ip(screen_rect)

    # Collision with timer
    if player.colliderect(timerbox):
        overlap_links = player.right - timerbox.left
        overlap_rechts = timerbox.right - player.left
        overlap_oben = player.bottom - timerbox.top
        overlap_unten = timerbox.bottom - player.top

        kleinste = min(overlap_links, overlap_rechts, overlap_oben, overlap_unten)

        if kleinste == overlap_links:
            player.right = timerbox.left
        elif kleinste == overlap_rechts:
            player.left = timerbox.right
        elif kleinste == overlap_oben:
            player.bottom = timerbox.top
        elif kleinste == overlap_unten:
            player.top = timerbox.bottom

    # Collision with Heathbar
    if player.colliderect(heartbackbox):
        overlap_links2 = player.right - heartbackbox.left
        overlap_rechts2 = heartbackbox.right - player.left
        overlap_oben2 = player.bottom - heartbackbox.top
        overlap_unten2 = heartbackbox.bottom - player.top

        kleinste2 = min(overlap_links2, overlap_rechts2, overlap_oben2, overlap_unten2)

        if kleinste2 == overlap_links2:
            player.right = heartbackbox.left
        elif kleinste2 == overlap_rechts2:
            player.left = heartbackbox.right
        elif kleinste2 == overlap_oben2:
            player.bottom = heartbackbox.top
        elif kleinste2 == overlap_unten2:
            player.top = heartbackbox.bottom

    # Collision with chests (Steine)
    if settingsmenu == False and needmainmenu == False and timeover == False:
        for box in chestboxes:
            if player.colliderect(box.inflate(6, 6)):
                raw_touch = True
                last_chest_touch_time = pygame.time.get_ticks()

            if player.colliderect(box):
                overlap_links = player.right - box.left
                overlap_rechts = box.right - player.left
                overlap_oben = player.bottom - box.top
                overlap_unten = box.bottom - player.top

                kleinste = min(overlap_links, overlap_rechts, overlap_oben, overlap_unten)

                if kleinste == overlap_links:
                    player.right = box.left
                elif kleinste == overlap_rechts:
                    player.left = box.right
                elif kleinste == overlap_oben:
                    player.bottom = box.top
                elif kleinste == overlap_unten:
                    player.top = box.bottom

    now = pygame.time.get_ticks()
    if raw_touch:
        chest_collision = True
    elif now - last_chest_touch_time >= chest_untouch_cooldown:
        chest_collision = False

    chest_collision_ended = was_colliding and not chest_collision



# Drawing the Objects -------------------------------------------------------------------------

def draw_objects():
    if needmainmenu == True:
        if menu_bg_surf is not None:
            screen.blit(menu_bg_surf, (0, 0))
        else:
            screen.fill((32, 32, 32))
    elif settingsmenu == True:
        screen.fill((32, 32, 32))
    elif bg_surf is not None:
        screen.blit(bg_surf, (0, 0))
    else:
        screen.fill((32, 32, 32))

    # Draw player & timer box
    if settingsmenu == False and needmainmenu == False:
        for box in chestboxes:
            if chestbild_surf is not None:
                screen.blit(chestbild_surf, box.topleft)
            else:
                pygame.draw.rect(screen, (0, 0, 0), box)
                pygame.draw.rect(screen, (255, 255, 255), box, 2)
        for chest in pickupchests:
            if pickupchest_surf is not None:
                screen.blit(pickupchest_surf, chest.topleft)
            else:
                pygame.draw.rect(screen, (180, 120, 40), chest)
                pygame.draw.rect(screen, (255, 255, 255), chest, 2)
        for potion in healing_potions:
            if potion_bild_surf is not None:
                screen.blit(potion_bild_surf, potion.topleft)
            else:
                pygame.draw.rect(screen, (0, 200, 90), potion)
                pygame.draw.rect(screen, (255, 255, 255), potion, 2)
        for enemy in enemies:
            if enemy_bild_surf is not None:
                screen.blit(enemy_bild_surf, enemy["rect"].topleft)
            else:
                pygame.draw.rect(screen, (180, 50, 50), enemy["rect"])
                pygame.draw.rect(screen, (255, 255, 255), enemy["rect"], 2)
        now_ticks = pygame.time.get_ticks()

        if playerbild_surf is not None:
            screen.blit(playerbild_surf, player.topleft)
            if now_ticks < healin_flash_until:
                pygame.draw.rect(screen, (0, 255, 0), player, 2)
            elif now_ticks < damage_flash_until:
                pygame.draw.rect(screen, (255, 0, 0), player, 2)
        else:
            if now_ticks < healin_flash_until:
                pygame.draw.rect(screen, (0, 255, 0), player)
            elif now_ticks < damage_flash_until:
                pygame.draw.rect(screen, (255, 0, 0), player)
            else:
                pygame.draw.rect(screen, (0, 0, 0), player)
            pygame.draw.rect(screen, (255, 255, 255), player, 2)

        if displaypickupKey == True and timeover == False:
            pickup_key_box.midbottom = (player.centerx, player.top - 6)
            pickup_key_box.clamp_ip(screen.get_rect())
            pygame.draw.rect(screen, (0, 0, 0), pickup_key_box)
            pygame.draw.rect(screen, (255, 255, 255), pickup_key_box, 1)
        pygame.draw.rect(screen, (0, 0, 0), timerbox)
        pygame.draw.rect(screen, (255, 255, 255), timerbox, 2)
        pygame.draw.rect(screen, (0, 0, 0), heartbackbox)
        pygame.draw.rect(screen, (255, 255, 255), heartbackbox, 2)
        if heartbild_surf is not None:
            if lives >= 1:
                screen.blit(heartbild_surf, heartbox1.topleft)
            if lives >= 2:
                screen.blit(heartbild_surf, heartbox2.topleft)
            if lives >= 3:
                screen.blit(heartbild_surf, heartbox3.topleft)
            if lives >= 4:
                screen.blit(heartbild_surf, heartbox4.topleft)

    # Draw Game Over boxes
    if timeover == True and settingsmenu == False and needmainmenu == False:
        pygame.draw.rect(screen, (0, 0, 0), Gameoverbox)
        pygame.draw.rect(screen, (255, 255, 255), Gameoverbox, 2)
        pygame.draw.rect(screen, (0, 0, 0), retry_box)
        pygame.draw.rect(screen, (255, 255, 255), retry_box, 2)
        pygame.draw.rect(screen, (0, 0, 0), setting_box)
        pygame.draw.rect(screen, (255, 255, 255), setting_box, 2)
        pygame.draw.rect(screen, (0, 0, 0), quit_box)
        pygame.draw.rect(screen, (255, 255, 255), quit_box, 2)

    # Draw Settings menu & slider
    if settingsmenu == True and needmainmenu == False:
        pygame.draw.rect(screen, (0, 0, 0), settingsmenubox)
        pygame.draw.rect(screen, (255, 255, 255), settingsmenubox, 2)
        pygame.draw.rect(screen, (0, 0, 0), savesettingsbox)
        pygame.draw.rect(screen, (255, 255, 255), savesettingsbox, 2)
        pygame.draw.rect(screen, (0, 0, 0), cancelsettingsbox)
        pygame.draw.rect(screen, (255, 255, 255), cancelsettingsbox, 2)

        # Slider drawing Movementspeed
        pygame.draw.rect(screen, (255, 255, 255), slider_bar)
        steps = abs(min_value - max_value)
        step_width = slider_bar.width / max(1, steps)
        for step in range(steps + 1):
            tick_x = int(slider_bar.left + step * step_width)
            pygame.draw.line(screen, (255, 255, 255), (tick_x, slider_bar.top - 5), (tick_x, slider_bar.bottom + 5), 2)
        pygame.draw.rect(screen, (0, 0, 0), slider_knob)
        pygame.draw.rect(screen, (255, 255, 255), slider_knob, 2)

        # Slider drawing 2 Start Difficulti
        pygame.draw.rect(screen, (255, 255, 255), slider_bar2)
        steps2 = abs(min_value2 - max_value2)
        step_width2 = slider_bar2.width / max(1, steps2)
        for step in range(steps2 + 1):
            tick_x = int(slider_bar2.left + step * step_width2)
            pygame.draw.line(screen, (255, 255, 255), (tick_x, slider_bar2.top - 5), (tick_x, slider_bar2.bottom + 5), 2)
        pygame.draw.rect(screen, (0, 0, 0), slider_knob2)
        pygame.draw.rect(screen, (255, 255, 255), slider_knob2, 2)

    if needmainmenu == True:
        pygame.draw.rect(screen, (0, 0, 0), Gametitelbox)
        pygame.draw.rect(screen, (255, 255, 255), Gametitelbox, 2)
        pygame.draw.rect(screen, (0, 0, 0), startgamebox)
        pygame.draw.rect(screen, (255, 255, 255), startgamebox, 2)
        pygame.draw.rect(screen, (0, 0, 0), settinmainmenubox)
        pygame.draw.rect(screen, (255, 255, 255), settinmainmenubox, 2)
        if quit_symbole_surf is not None:
            screen.blit(quit_symbole_surf, mainmenu_quit_box.topleft)
            pygame.draw.rect(screen, (255, 255, 255), mainmenu_quit_box, 2)
        else:
            pygame.draw.rect(screen, (0, 0, 0), mainmenu_quit_box)
            pygame.draw.rect(screen, (255, 255, 255), mainmenu_quit_box, 2)



# Drawing the Text -----------------------------------------------------------------

def draw_text():
    sw, sh = screen.get_size()

    # Timer count
    if settingsmenu == False and needmainmenu == False:
        time_surface = font.render(f"{timeleft}", True, (255, 255, 255))
        time_rect = time_surface.get_rect(center=timerbox.center)
        screen.blit(time_surface, time_rect)

        points_surface = font.render(f"Points: {Points}", True, (255, 255, 255))
        points_rect = points_surface.get_rect(topright=(sw - 170, 20))
        screen.blit(points_surface, points_rect)

        chest_count_surface = font.render(f"x {collected_chests}", True, (255, 255, 255))
        chest_count_rect = chest_count_surface.get_rect(topright=(sw - 25, 20))
        screen.blit(chest_count_surface, chest_count_rect)
        if chest_counter_surf is not None:
            chest_icon_rect = chest_counter_surf.get_rect(midright=(chest_count_rect.left - 6, chest_count_rect.centery))
            screen.blit(chest_counter_surf, chest_icon_rect)

        if displaypickupKey == True and timeover == False:
            key_surface = pickup_font.render("E", True, (255, 255, 255))
            key_rect = key_surface.get_rect(center=pickup_key_box.center)
            screen.blit(key_surface, key_rect)

    # Game Over Text
    if timeover == True and settingsmenu == False and needmainmenu == False:
        info_surface = font.render("Time is up!!", True, (255, 255, 255))
        info_rect = info_surface.get_rect(center=Gameoverbox.center)
        screen.blit(info_surface, info_rect)

        info_surface = font.render("Try again?", True, (255, 255, 255))
        info_rect = info_surface.get_rect(center=retry_box.center)
        screen.blit(info_surface, info_rect)

        info_surface = font.render("Settings!", True, (255, 255, 255))
        info_rect = info_surface.get_rect(center=setting_box.center)
        screen.blit(info_surface, info_rect)

        info_surface = font.render("Quit?", True, (255, 255, 255))
        info_rect = info_surface.get_rect(center=quit_box.center)
        screen.blit(info_surface, info_rect)

    # Settingsmenu
    if settingsmenu == True and needmainmenu == False:
        info_surface = font.render("Back", True, (255, 255, 255))
        info_rect = info_surface.get_rect(center=cancelsettingsbox.center)
        screen.blit(info_surface, info_rect)

        save_color = (255, 255, 255) if (current_value != Userspeed_setting or current_value2 != starttimefaktor) else (128, 128, 128)
        info_surface = font.render("Save", True, save_color)
        info_rect = info_surface.get_rect(center=savesettingsbox.center)
        screen.blit(info_surface, info_rect)

        speed_surface = font.render(f"Movement Speed: {current_value}", True, (255, 255, 255))
        speed_rect = speed_surface.get_rect(midbottom=(slider_bar.centerx, slider_bar.top - 15))
        screen.blit(speed_surface, speed_rect)

        diff_surface = font.render(f"Start Difficulti: {current_value2}", True, (255, 255, 255))
        diff_rect = diff_surface.get_rect(midbottom=(slider_bar2.centerx, slider_bar2.top - 15))
        screen.blit(diff_surface, diff_rect)

        if current_value == 1:
            info_surface = font.render("WHAT?", True, (255, 255, 255))
            info_rect = info_surface.get_rect(midleft=(slider_bar.right + 25, slider_bar.centery))
            screen.blit(info_surface, info_rect)

        if current_value2 == 1:
            info_surface = font.render("INSANE", True, (255, 255, 255))
            info_rect = info_surface.get_rect(midleft=(slider_bar2.right + 25, slider_bar2.centery))
            screen.blit(info_surface, info_rect)

    if needmainmenu == True:
        info_surface = font.render("Treasure  Crawler", True, (255, 255, 255))
        info_rect = info_surface.get_rect(center=Gametitelbox.center)
        screen.blit(info_surface, info_rect)

        info_surface = font.render("Start Try", True, (255, 255, 255))
        info_rect = info_surface.get_rect(center=startgamebox.center)
        screen.blit(info_surface, info_rect)

        info_surface = font.render("Settings", True, (255, 255, 255))
        info_rect = info_surface.get_rect(center=settinmainmenubox.center)
        screen.blit(info_surface, info_rect)

        if quit_symbole_surf is None:
            info_surface = font.render("Quit", True, (255, 255, 255))
            info_rect = info_surface.get_rect(center=mainmenu_quit_box.center)
            screen.blit(info_surface, info_rect)



# Check Events ---------------------------------------------------------------------

def check_events():
    global run, settingsmenu, dragging, dragging2, Userspeed_setting, current_value, current_value2, move_interval, starttimefaktor, needmainmenu, playertookdamag
    global tookhealing
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_F11:
                toggle_fullscreen()

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and settingsmenu == False:
            if timeover and retry_box.collidepoint(event.pos):
                reset_game()

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and settingsmenu == False:
            if timeover and quit_box.collidepoint(event.pos):
                run = False

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and settingsmenu == False:
            if timeover and setting_box.collidepoint(event.pos):
                current_value = Userspeed_setting
                current_value2 = starttimefaktor
                settingsmenu = True

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and settingsmenu == True:
            if slider_knob.collidepoint(event.pos) or slider_bar.collidepoint(event.pos):
                dragging = True
            if slider_knob2.collidepoint(event.pos) or slider_bar2.collidepoint(event.pos):
                dragging2 = True
            if cancelsettingsbox.collidepoint(event.pos):
                current_value = Userspeed_setting
                current_value2 = starttimefaktor
                settingsmenu = False
            if savesettingsbox.collidepoint(event.pos):
                Userspeed_setting = current_value
                starttimefaktor = current_value2
                move_interval = Userspeed_setting
                settingsmenu = False

        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            dragging = False
            dragging2 = False

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and needmainmenu == True:
            if startgamebox.collidepoint(event.pos):
                needmainmenu = False
                reset_game()
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and needmainmenu == True:
            if settinmainmenubox.collidepoint(event.pos):
                needmainmenu = False
                settingsmenu = True
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and needmainmenu == True:
            if mainmenu_quit_box.collidepoint(event.pos):
                run = False



#==============================================================================
#MAIN WHILE
#==============================================================================

impuls = False
while_counter = 0
move_interval = Userspeed_setting

while run:

    if firstgamestart == False:
        needmainmenu = True

    check_events()
    update_timer()
    update_pickup_chests()
    update_healing_potions()
    update_enemies()
    update_slider()
    draw_objects()
    draw_text()

    if impuls == True:
        move_player()
        enemy_move_counter += 1
        if enemy_move_counter >= enemy_step_interval:
            move_enemies()
            enemy_move_counter = 0
        impuls = False

    if while_counter >= move_interval:
        impuls = True
        while_counter = 0

    check_collisions()
    check_enemy_player_collision()
    collect_pickup_chests()
    collect_healing_potions()
    pygame.display.update()
    while_counter += 2

    firstgamestart = True

    if settingsmenu == False and needmainmenu == False and timeover == False:
        displaypickupKey = False

    playerdamage()
    playpicktdrop()
    roundsucces()

pygame.quit()