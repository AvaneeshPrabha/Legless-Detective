import pygame
import random
import math

pygame.init()

width = 1200
height = 750
screen = pygame.display.set_mode((width, height))
pygame.display.set_caption("8-Bit Jam - Legless Detective")

clock = pygame.time.Clock()
framerate = 60

try:
    menu_bg = pygame.image.load("background.png").convert()
    menu_bg = pygame.transform.scale(menu_bg, (width, height))
except Exception:
    menu_bg = None

try:
    bg_image_1_game = pygame.image.load("background1.png").convert()
    bg_image_1_game = pygame.transform.scale(bg_image_1_game, (width, height))
except Exception:
    bg_image_1_game = None

try:
    bg_image_0 = pygame.image.load("map.png").convert()
    bg_image_0 = pygame.transform.scale(bg_image_0, (width, height))
except Exception:
    bg_image_0 = None

try:
    bg_image_1 = pygame.image.load("map1.png").convert()
    bg_image_1 = pygame.transform.scale(bg_image_1, (width, height))
except Exception:
    bg_image_1 = None

try:
    bg_image_2 = pygame.image.load("map2.png").convert()
    bg_image_2 = pygame.transform.scale(bg_image_2, (width, height))
except Exception:
    bg_image_2 = None

try:
    clipboard_img = pygame.image.load("clipboard.png").convert_alpha()
    clipboard_img = pygame.transform.scale(clipboard_img, (500, 660))
except Exception:
    clipboard_img = None

try:
    shop_img = pygame.image.load("shop.png").convert_alpha()
    shop_h = 320
    shop_w = int(shop_img.get_width() * (shop_h / shop_img.get_height()))
    shop_img = pygame.transform.scale(shop_img, (shop_w, shop_h))
except Exception:
    shop_img = None

try:
    logo_image = pygame.image.load("LEGLESS-DETECTIVE-8-22-2026.png").convert_alpha()
    logo_w = 650
    logo_h = int(logo_image.get_height() * (logo_w / logo_image.get_width()))
    logo_image = pygame.transform.scale(logo_image, (logo_w, logo_h))
except Exception:
    logo_image = None

player_frames = []
try:
    sheet = pygame.image.load("player_sheet.png").convert_alpha()
    cols, rows = 3, 4
    fw = sheet.get_width() // cols
    fh = sheet.get_height() // rows
    for r in range(rows):
        row_list = []
        for c in range(cols):
            sub = sheet.subsurface(pygame.Rect(c * fw, r * fh, fw, fh))
            # Increased sprite scale size here from (40, 60) to (60, 90)
            row_list.append(pygame.transform.scale(sub, (60, 90)))
        player_frames.append(row_list)
except Exception:
    player_frames = []

brown = (165, 42, 42)
red = (210, 50, 50)
blue = (50, 120, 210)
green = (40, 180, 80)
orange = (230, 130, 40)
purple = (175, 110, 230)
black = (5, 6, 9)
white = (235, 238, 245)
yellow = (240, 200, 75)
dark_gray = (40, 45, 55)
gray = (145, 150, 165)
cyan = (75, 220, 220)

player_rect = pygame.Rect(200, 500, 30, 50)
detective_speed = 250
money = 50
decline_button_counter = 0

player_dir = 0
anim_timer = 0
anim_frame = 0

try:
    font = pygame.font.SysFont("Courier", 18, bold=True)
    large_font = pygame.font.SysFont("Courier", 24, bold=True)
    grade_font = pygame.font.SysFont("Courier", 72, bold=True)
    small_font = pygame.font.SysFont("Courier", 13, bold=True)
except Exception:
    font = pygame.font.Font(None, 22)
    large_font = pygame.font.Font(None, 26)
    grade_font = pygame.font.Font(None, 80)
    small_font = pygame.font.Font(None, 15)

all_tools = {
    "magnifier": {"name": "Magnifying Glass", "price": 0, "sell": 0, "color": yellow},
    "flashlight": {"name": "Flashlight", "price": 50, "sell": 30, "color": white},
    "uv_light": {"name": "UV Light", "price": 50, "sell": 30, "color": purple},
    "brush": {"name": "Dusting Brush", "price": 60, "sell": 35, "color": orange},
    "thermal": {"name": "Thermal Scanner", "price": 70, "sell": 40, "color": red}
}

owned_tools = ["magnifier"]
equipped_tools = ["magnifier"]
selected_gadget = None

map_hitboxes = {
    0: [
        pygame.Rect(0, 0, width, 410), pygame.Rect(0, 0, 50, height), pygame.Rect(width - 50, 0, 50, height),
        pygame.Rect(0, height - 55, width, 55), pygame.Rect(290, 380, 115, 110),
        pygame.Rect(455, 335, 215, 160), pygame.Rect(700, 335, 420, 215), pygame.Rect(1030, 545, 90, 120),
    ],
    1: [
        pygame.Rect(0, 0, width, 410), pygame.Rect(0, 0, 50, height),
        pygame.Rect(width - 50, 0, 50, height), pygame.Rect(0, height - 55, width, 55), pygame.Rect(70, 430, 90, 150),
        pygame.Rect(450, 340, 85, 145), pygame.Rect(570, 375, 185, 120),
    ],
    2: [
        pygame.Rect(0, 0, width, 410), pygame.Rect(0, 0, 50, height), pygame.Rect(width - 50, 0, 50, height),
        pygame.Rect(0, height - 55, width, 55), pygame.Rect(170, 240, 90, 250), pygame.Rect(385, 335, 215, 160),
        pygame.Rect(645, 240, 50, 250), pygame.Rect(775, 360, 130, 130), pygame.Rect(930, 330, 110, 165),
    ]
}

class Evidence:
    def __init__(self, name, pos, required_gadget):
        self.name = name
        self.center = pos
        self.radius = 25
        self.rect = pygame.Rect(pos[0] - 40, pos[1] - 40, 80, 80)
        self.required_gadget = required_gadget
        self.found = False

    def draw(self, surface):
        if self.found:
            pygame.draw.circle(surface, green, self.center, self.radius)
            pygame.draw.circle(surface, white, self.center, self.radius, 3)
            draw_text(self.name, self.rect.x - 10, self.rect.y - 25, white, small_font)

cases = [
    {
        "id": 1,
        "title": "CASE #001: Sample Apartment",
        "map_id": 0,
        "riddles": ["Hairline scratches mar the cabinet finish..."],
        "evidence": [
            Evidence("Cabinet Clue", (885, 470), "magnifier")
        ]
    },
    {
        "id": 2,
        "title": "CASE #002: Bathroom Incident",
        "map_id": 1,
        "riddles": [
            "Deep pitch shadows hide the plumbing base...",
            "Chemical residues react under dark radiation...",
            "Microscopic fibers cling to the bathmat surface..."
        ],
        "evidence": [
            Evidence("Toilet Clue", (115, 505), "flashlight"),
            Evidence("Mirror Clue", (990, 380), "uv_light"),
            Evidence("Mat Clue", (660, 610), "magnifier")
        ]
    },
    {
        "id": 3,
        "title": "CASE #003: Couch Traces",
        "map_id": 0,
        "riddles": [
            "Invisible fluids glow beneath specialized wavelengths...",
            "Latent grease prints cover the armrest grain..."
        ],
        "evidence": [
            Evidence("Footprint", (550, 460), "uv_light"),
            Evidence("Armrest Print", (460, 420), "brush")
        ]
    },
    {
        "id": 4,
        "title": "CASE #004: Living Room Mystery",
        "map_id": 2,
        "riddles": [
            "Heavy pitch darkness coats the clockwork gears...",
            "Micro-groove alterations distort vinyl playback...",
            "Residual thermal heat lingers near the hearth..."
        ],
        "evidence": [
            Evidence("Clock Gear", (215, 365), "flashlight"),
            Evidence("Vinyl Scratch", (840, 425), "magnifier"),
            Evidence("Thermal Trace", (985, 410), "thermal")
        ]
    }
]

class Button:
    def __init__(self, x, y, w, h, text, color=blue):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.color = color

    def draw(self, surface):
        mouse_pos = pygame.mouse.get_pos()
        hovered = self.rect.collidepoint(mouse_pos)
        bg_col = (min(255, self.color[0] + 30), min(255, self.color[1] + 30), min(255, self.color[2] + 30)) if hovered else self.color
        
        pygame.draw.rect(surface, bg_col, self.rect)
        pygame.draw.rect(surface, white, self.rect, 2)
        
        text_surf = font.render(self.text, True, white)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)

    def clicked(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return self.rect.collidepoint(event.pos)
        return False

cb_x, cb_y = (width - 500) // 2 + 100, (height - 660) // 2 + 10
cb_center_x = cb_x + 250

start_button = Button(width // 2 - 100, 520, 200, 55, "PLAY GAME", green)
accept_button = Button(cb_center_x - 145, cb_y + 535, 130, 40, "ACCEPT", green)
decline_button = Button(cb_center_x + 15, cb_y + 535, 130, 40, "DECLINE", red)
shop_button = Button(60, 540, 160, 45, "OPEN SHOP", cyan)
leave_shop_btn = Button(500, 660, 200, 45, "BACK TO CASE", green)
equip_done_btn = Button(500, 660, 200, 45, "CONFIRM LOADOUT", green)
continue_summary_btn = Button(width // 2 - 100, 520, 200, 50, "CONTINUE", green)

menu = "menu"
clipboard = "clipboard"
shop = "shop"
equip = "equip"
investigation = "investigation"
gadget_select = "gadget_select"
case_summary = "case_summary"
phone_call = "phone_call"
game_over = "game_over"
victory = "victory"

game_state = menu
current_case_index = 0
active_evidence_list = []

case_time_limit = 90
case_start_ticks = 0
time_taken_seconds = 0
case_letter_grade = "S"
grade_color = green

def draw_text(text, x, y, color=white, font_obj=font):
    surf = font_obj.render(text, True, color)
    screen.blit(surf, (x, y))

def draw_centered_text(text, x, y, color=white, font_obj=font):
    surf = font_obj.render(text, True, color)
    rect = surf.get_rect(center=(x, y))
    screen.blit(surf, rect)

def draw_wrapped_text(text, x, y, max_w, line_h, color=black, font_obj=font):
    words = text.split(' ')
    lines = []
    current_line = ""
    for word in words:
        if font_obj.size(current_line + word + " ")[0] <= max_w:
            current_line += word + " "
        else:
            lines.append(current_line)
            current_line = word + " "
    lines.append(current_line)

    for i, line in enumerate(lines):
        surf = font_obj.render(line.strip(), True, color)
        rect = surf.get_rect(center=(x, y + i * line_h))
        screen.blit(surf, rect)

def calculate_letter_rating(elapsed_seconds, decline_count, completed_all):
    if not completed_all or elapsed_seconds >= case_time_limit:
        return "F", red

    grades = ["S", "A", "B", "C", "D"]
    colors = [cyan, green, yellow, orange, red]

    if elapsed_seconds <= 20:
        index = 0
    elif elapsed_seconds <= 40:
        index = 1
    elif elapsed_seconds <= 60:
        index = 2
    elif elapsed_seconds <= 80:
        index = 3
    else:
        index = 4

    if decline_count > 0:
        index = min(4, index + decline_count)

    return grades[index], colors[index]

def load_case(index):
    global active_evidence_list, case_start_ticks, selected_gadget, game_state, player_rect
    active_evidence_list = cases[index]["evidence"]
    for ev in active_evidence_list:
        ev.found = False
    player_rect.x = 200
    player_rect.y = 550
    case_start_ticks = pygame.time.get_ticks()
    selected_gadget = equipped_tools[0] if equipped_tools else None
    game_state = investigation

running = True
while running:
    dt = clock.tick(framerate) / 1000.0
    mouse_x, mouse_y = pygame.mouse.get_pos()
    gadget_rect = pygame.Rect(mouse_x - 40, mouse_y - 30, 80, 60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if game_state == menu:
            if start_button.clicked(event):
                current_case_index = 0
                decline_button_counter = 0
                money = 50
                owned_tools = ["magnifier"]
                equipped_tools = ["magnifier"]
                game_state = clipboard

        elif game_state == clipboard:
            if accept_button.clicked(event):
                game_state = equip
            elif decline_button.clicked(event):
                if current_case_index == 0:
                    game_state = equip
                else:
                    decline_button_counter += 1
                    if decline_button_counter >= 2:
                        game_state = phone_call
                    else:
                        current_case_index += 1
                        if current_case_index >= len(cases):
                            game_state = victory

            elif shop_button.clicked(event) and current_case_index > 0:
                game_state = shop

        elif game_state == shop:
            if leave_shop_btn.clicked(event):
                game_state = clipboard
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                y_off = 160
                for key, tool in all_tools.items():
                    buy_rect = pygame.Rect(940, y_off + 10, 90, 35)
                    sell_rect = pygame.Rect(1045, y_off + 10, 90, 35)
                    if buy_rect.collidepoint(event.pos):
                        if key not in owned_tools and money >= tool["price"]:
                            money -= tool["price"]
                            owned_tools.append(key)
                            if len(equipped_tools) < 3:
                                equipped_tools.append(key)
                    elif sell_rect.collidepoint(event.pos):
                        if key in owned_tools and key != "magnifier":
                            money += tool["sell"]
                            owned_tools.remove(key)
                            if key in equipped_tools:
                                equipped_tools.remove(key)
                    y_off += 70

        elif game_state == equip:
            if equip_done_btn.clicked(event) and len(equipped_tools) > 0:
                load_case(current_case_index)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                y_off = 220
                for tool_key in owned_tools:
                    item_rect = pygame.Rect(width // 2 - 200, y_off, 400, 45)
                    if item_rect.collidepoint(event.pos):
                        if tool_key in equipped_tools:
                            if len(equipped_tools) > 1:
                                equipped_tools.remove(tool_key)
                        elif len(equipped_tools) < 3:
                            equipped_tools.append(tool_key)
                    y_off += 60

        elif game_state == investigation:
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 3:
                    game_state = gadget_select
                elif event.button == 1:
                    for ev in active_evidence_list:
                        is_gadget_over = gadget_rect.colliderect(ev.rect)
                        is_player_near = player_rect.inflate(120, 120).colliderect(ev.rect)
                        if not ev.found and (is_gadget_over or is_player_near):
                            if selected_gadget == ev.required_gadget:
                                ev.found = True

                    if all(ev.found for ev in active_evidence_list):
                        time_taken_seconds = (pygame.time.get_ticks() - case_start_ticks) // 1000
                        case_letter_grade, grade_color = calculate_letter_rating(time_taken_seconds, decline_button_counter, True)
                        
                        reward_multiplier = {"S": 150, "A": 120, "B": 100, "C": 75, "D": 50, "F": 0}
                        money += reward_multiplier.get(case_letter_grade, 50)
                        
                        game_state = case_summary

        elif game_state == gadget_select:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1 and len(equipped_tools) >= 1:
                    selected_gadget = equipped_tools[0]
                    game_state = investigation
                elif event.key == pygame.K_2 and len(equipped_tools) >= 2:
                    selected_gadget = equipped_tools[1]
                    game_state = investigation
                elif event.key == pygame.K_3 and len(equipped_tools) >= 3:
                    selected_gadget = equipped_tools[2]
                    game_state = investigation
                elif event.key == pygame.ESCAPE:
                    game_state = investigation

        elif game_state == case_summary:
            if continue_summary_btn.clicked(event):
                current_case_index += 1
                if current_case_index >= len(cases):
                    game_state = victory
                else:
                    game_state = clipboard

        elif game_state in (phone_call, game_over, victory):
            if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                if game_state == phone_call:
                    game_state = game_over
                else:
                    game_state = menu

    if game_state == investigation:
        keys = pygame.key.get_pressed()
        dx, dy = 0, 0
        if keys[pygame.K_a] or keys[pygame.K_LEFT]: dx -= 1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]: dx += 1
        if keys[pygame.K_w] or keys[pygame.K_UP]: dy -= 1
        if keys[pygame.K_s] or keys[pygame.K_DOWN]: dy += 1

        if dx < 0:
            player_dir = 1
        elif dx > 0:
            player_dir = 2
        elif dy < 0:
            player_dir = 3
        elif dy > 0:
            player_dir = 0

        is_moving = dx != 0 or dy != 0
        if is_moving:
            anim_timer += dt
            if anim_timer >= 0.15:
                anim_timer = 0
                anim_frame = (anim_frame + 1) % 3
        else:
            anim_frame = 1

        move_dx = dx * detective_speed * dt
        move_dy = dy * detective_speed * dt

        current_map_id = cases[current_case_index]["map_id"]
        hitboxes = map_hitboxes.get(current_map_id, [])

        new_rect = player_rect.move(move_dx, 0)
        if not any(new_rect.colliderect(b) for b in hitboxes):
            player_rect = new_rect

        new_rect = player_rect.move(0, move_dy)
        if not any(new_rect.colliderect(b) for b in hitboxes):
            player_rect = new_rect

    screen.fill(black)

    if game_state == menu:
        if menu_bg:
            screen.blit(menu_bg, (0, 0))

        ticks = pygame.time.get_ticks()
        tilt_angle = math.sin(ticks * 0.003) * 4

        if logo_image:
            rotated_logo = pygame.transform.rotate(logo_image, tilt_angle)
            logo_rect = rotated_logo.get_rect(center=(width // 2, 250))
            screen.blit(rotated_logo, logo_rect)
        else:
            draw_centered_text("LEGLESS DETECTIVE", width // 2, 200, yellow, large_font)

        start_button.draw(screen)

    else:
        if bg_image_1_game:
            screen.blit(bg_image_1_game, (0, 0))

        if game_state == clipboard:
            if shop_img:
                screen.blit(shop_img, (60, 180))

            if clipboard_img:
                screen.blit(clipboard_img, (cb_x, cb_y))

            case_data = cases[current_case_index]
            draw_wrapped_text(case_data["title"], cb_center_x, cb_y + 195, 340, 24, dark_gray, large_font)
            draw_centered_text(f"MONEY: ${money}", cb_center_x, cb_y + 265, green, font)
            draw_centered_text("INVESTIGATION NOTES:", cb_center_x, cb_y + 310, dark_gray, font)

            y_stmt = cb_y + 350
            for stmt in case_data["riddles"]:
                draw_wrapped_text(f"- {stmt}", cb_center_x, y_stmt, 330, 18, black, small_font)
                y_stmt += 45

            if current_case_index == 0:
                draw_centered_text("(Mandatory First Case)", cb_center_x, cb_y + 490, red, font)

            accept_button.draw(screen)
            decline_button.draw(screen)
            if current_case_index > 0:
                shop_button.draw(screen)

        elif game_state == shop:
            draw_centered_text("DETECTIVE SUPPLY SHOP", width // 2, 50, yellow, large_font)
            draw_centered_text(f"CURRENT MONEY: ${money}", width // 2, 90, green, font)

            if shop_img:
                screen.blit(shop_img, (60, 160))

            y_off = 160
            for key, tool in all_tools.items():
                pygame.draw.rect(screen, dark_gray, (480, y_off, 670, 55))
                pygame.draw.rect(screen, white, (480, y_off, 670, 55), 2)
                status = "[OWNED]" if key in owned_tools else f"${tool['price']}"
                draw_text(f"{tool['name']} ({status})", 500, y_off + 18, tool["color"], font)

                b_buy = Button(940, y_off + 10, 90, 35, "BUY", green if key not in owned_tools else gray)
                b_buy.draw(screen)

                b_sell = Button(1045, y_off + 10, 90, 35, "SELL", red if (key in owned_tools and key != "magnifier") else gray)
                b_sell.draw(screen)
                y_off += 70

            leave_shop_btn.draw(screen)

        elif game_state == equip:
            draw_centered_text("SELECT LOADOUT (MAX 3)", width // 2, 80, yellow, large_font)
            draw_centered_text(f"EQUIPPED: {len(equipped_tools)} / 3", width // 2, 130, white, font)

            y_off = 220
            for tool_key in owned_tools:
                tool = all_tools[tool_key]
                is_eq = tool_key in equipped_tools
                box_col = green if is_eq else dark_gray
                pygame.draw.rect(screen, box_col, (width // 2 - 200, y_off, 400, 45))
                pygame.draw.rect(screen, white, (width // 2 - 200, y_off, 400, 45), 3)
                lbl = f"{tool['name']} [EQUIPPED]" if is_eq else tool['name']
                draw_centered_text(lbl, width // 2, y_off + 22, white, font)
                y_off += 60

            equip_done_btn.draw(screen)

        elif game_state in (investigation, gadget_select):
            current_map_id = cases[current_case_index]["map_id"]
            if current_map_id == 2 and bg_image_2:
                screen.blit(bg_image_2, (0, 0))
            elif current_map_id == 1 and bg_image_1:
                screen.blit(bg_image_1, (0, 0))
            elif current_map_id == 0 and bg_image_0:
                screen.blit(bg_image_0, (0, 0))

            if len(player_frames) > 0:
                sprite = player_frames[player_dir][anim_frame]
                sprite_rect = sprite.get_rect(center=player_rect.center)
                screen.blit(sprite, sprite_rect)
            else:
                pygame.draw.rect(screen, black, player_rect)
                pygame.draw.rect(screen, white, player_rect, 2)

            for ev in active_evidence_list:
                ev.draw(screen)

            if selected_gadget and game_state == investigation and selected_gadget in all_tools:
                tool_data = all_tools[selected_gadget]
                base_color = tool_data["color"]

                is_over_evidence = any(not ev.found and gadget_rect.colliderect(ev.rect) for ev in active_evidence_list)
                if is_over_evidence:
                    tool_color = (int(base_color[0] * 0.4), int(base_color[1] * 0.4), int(base_color[2] * 0.4))
                else:
                    tool_color = base_color

                pygame.draw.rect(screen, tool_color, gadget_rect)
                pygame.draw.rect(screen, black, gadget_rect, 3)
                draw_centered_text(tool_data["name"], mouse_x, mouse_y + 45, tool_color, small_font)

            found_count = sum(1 for ev in active_evidence_list if ev.found)
            total_count = len(active_evidence_list)

            elapsed_seconds = (pygame.time.get_ticks() - case_start_ticks) // 1000
            time_remaining = max(0, case_time_limit - elapsed_seconds)

            pygame.draw.rect(screen, black, (10, 10, 480, 45))
            pygame.draw.rect(screen, white, (10, 10, 480, 45), 3)
            timer_col = green if time_remaining > 20 else red
            draw_text(f"CLUES: {found_count}/{total_count}  TIME: {time_remaining:02d}s  MONEY: ${money}", 20, 22, timer_col, font)

            if time_remaining <= 0 and not all(ev.found for ev in active_evidence_list):
                time_taken_seconds = case_time_limit
                case_letter_grade, grade_color = calculate_letter_rating(time_taken_seconds, decline_button_counter, False)
                game_state = case_summary

            if game_state == gadget_select:
                overlay = pygame.Surface((width, height), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 200))
                screen.blit(overlay, (0, 0))

                pygame.draw.rect(screen, dark_gray, (width // 2 - 250, 150, 500, 350))
                pygame.draw.rect(screen, white, (width // 2 - 250, 150, 500, 350), 4)

                draw_centered_text("SELECT HOTBAR TOOL (1-3)", width // 2, 200, white, large_font)
                for i, slot in enumerate(equipped_tools):
                    t_name = all_tools[slot]["name"]
                    t_col = all_tools[slot]["color"]
                    draw_text(f"{i+1}: {t_name}", width // 2 - 180, 280 + (i * 50), t_col, font)

        elif game_state == case_summary:
            pygame.draw.rect(screen, dark_gray, (width // 2 - 250, 100, 500, 400))
            pygame.draw.rect(screen, white, (width // 2 - 250, 100, 500, 400), 4)

            draw_centered_text("CASE EVALUATION REPORT", width // 2, 140, yellow, large_font)
            draw_centered_text(f"Time Taken: {time_taken_seconds} seconds", width // 2, 190, white, font)

            if decline_button_counter == 1:
                draw_centered_text("Declined Case Penalty Applied (-1 Grade)", width // 2, 220, red, small_font)

            draw_centered_text("GRADE", width // 2, 260, white, font)
            draw_centered_text(case_letter_grade, width // 2, 330, grade_color, grade_font)

            continue_summary_btn.draw(screen)

        elif game_state == phone_call:
            pygame.draw.rect(screen, red, (width // 2 - 300, 150, 600, 380))
            pygame.draw.rect(screen, white, (width // 2 - 300, 150, 600, 380), 4)

            draw_centered_text("INCOMING CALL: CHIEF", width // 2, 200, white, large_font)
            draw_centered_text('"Agent! You turned down too many cases!"', width // 2, 280, white, font)
            draw_centered_text('"The department has no room for refusal."', width // 2, 330, white, font)
            draw_centered_text('"YOU ARE FIRED!"', width // 2, 380, yellow, large_font)
            draw_centered_text("Press ENTER...", width // 2, 460, gray, font)

        elif game_state == game_over:
            draw_centered_text("GAME OVER", width // 2, height // 2 - 20, red, large_font)
            draw_centered_text("Fired from the force.", width // 2, height // 2 + 30, white, font)
            draw_centered_text("Press ENTER to return to menu", width // 2, height // 2 + 80, gray, font)

        elif game_state == victory:
            draw_centered_text("ALL CASES SOLVED!", width // 2, height // 2 - 20, green, large_font)
            draw_centered_text("Press ENTER to return to menu", width // 2, height // 2 + 40, white, font)

    pygame.display.flip()

pygame.quit()
