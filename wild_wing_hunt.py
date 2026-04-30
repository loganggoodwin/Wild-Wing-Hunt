"""
Wild Wing Hunt
Author: Logan Garth Goodwin

A retro Duck Hunt-inspired arcade game using mouse aiming.
Run with: python wild_wing_hunt.py
"""

from __future__ import annotations

import math
import random
import sys
from dataclasses import dataclass
from pathlib import Path

import pygame

# -----------------------------
# Setup helpers
# -----------------------------

def app_path() -> Path:
    """Return the folder this script lives in, with a safe fallback for unusual launchers."""
    try:
        return Path(__file__).resolve().parent
    except NameError:
        return Path.cwd()


BASE_DIR = app_path()
ASSET_DIR = BASE_DIR / "assets"
TITLE_IMAGE_PATH = ASSET_DIR / "wild_wing_hunt_title.png"

WIDTH, HEIGHT = 960, 720
FPS = 60
GROUND_Y = 548
MAX_TARGETS = 10
PASS_TARGETS = 5
SHOTS_PER_DUCK = 3

# Old-console inspired palette
BLACK = (8, 10, 16)
WHITE = (245, 245, 235)
YELLOW = (255, 207, 52)
ORANGE = (255, 121, 34)
RED = (232, 48, 42)
BLUE = (50, 142, 237)
DARK_BLUE = (13, 31, 72)
GREEN = (139, 220, 58)
DARK_GREEN = (32, 94, 42)
BROWN = (121, 72, 35)
TAN = (226, 184, 130)
WATER = (28, 73, 115)
PANEL = (5, 8, 12)
PANEL_BORDER = (74, 157, 255)


# -----------------------------
# Pixel text and graphics helpers
# -----------------------------

def load_title_image() -> pygame.Surface | None:
    if not TITLE_IMAGE_PATH.exists():
        return None
    try:
        img = pygame.image.load(str(TITLE_IMAGE_PATH)).convert_alpha()
        return pygame.transform.smoothscale(img, (WIDTH, HEIGHT))
    except pygame.error:
        return None


def make_font(size: int, bold: bool = True) -> pygame.font.Font:
    # Consolas/Courier creates a closer retro arcade look on Windows, with fallback elsewhere.
    names = ["consolas", "couriernew", "courier", "monospace"]
    font = pygame.font.SysFont(names, size, bold=bold)
    return font


def draw_text(
    surf: pygame.Surface,
    text: str,
    pos: tuple[int, int],
    font: pygame.font.Font,
    color: tuple[int, int, int] = WHITE,
    shadow: bool = True,
    center: bool = False,
) -> pygame.Rect:
    rendered = font.render(text, False, color)
    rect = rendered.get_rect()
    if center:
        rect.center = pos
    else:
        rect.topleft = pos
    if shadow:
        shadow_surf = font.render(text, False, BLACK)
        surf.blit(shadow_surf, rect.move(3, 3))
    surf.blit(rendered, rect)
    return rect


def draw_panel(surf: pygame.Surface, rect: pygame.Rect, title: str | None = None) -> None:
    pygame.draw.rect(surf, BLACK, rect)
    pygame.draw.rect(surf, PANEL_BORDER, rect, 4)
    pygame.draw.rect(surf, DARK_BLUE, rect.inflate(-8, -8), 2)
    if title:
        f = make_font(24)
        draw_text(surf, title, (rect.centerx, rect.y + 22), f, YELLOW, center=True)


def draw_scanlines(surf: pygame.Surface) -> None:
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    for y in range(0, HEIGHT, 4):
        pygame.draw.line(overlay, (0, 0, 0, 35), (0, y), (WIDTH, y))
    surf.blit(overlay, (0, 0))


def draw_marsh_background(surf: pygame.Surface, tick: int, title_image: pygame.Surface | None = None) -> None:
    """Draw a sunset marsh background that matches the provided title art."""
    # Sky gradient
    for y in range(HEIGHT):
        t = y / HEIGHT
        if y < GROUND_Y:
            # sunset sky from dark blue to orange
            r = int(10 + 240 * min(t * 1.3, 1))
            g = int(25 + 90 * min(t * 1.1, 1))
            b = int(85 - 55 * min(t, 1))
        else:
            r = int(15 + 8 * math.sin(tick / 50))
            g = int(45 + 10 * math.sin(tick / 55))
            b = int(72 + 15 * math.sin(tick / 60))
        pygame.draw.line(surf, (r, g, max(0, b)), (0, y), (WIDTH, y))

    # Sun and reflection
    pygame.draw.circle(surf, (255, 202, 76), (143, 468), 58)
    pygame.draw.rect(surf, (241, 106, 45), (85, 468, 116, 58))
    for i in range(12):
        y = 530 + i * 10
        width = 230 - i * 13
        pygame.draw.line(surf, (255, 168, 54), (143 - width // 2, y), (143 + width // 2, y), 3)

    # Distant tree line
    random.seed(7)
    for x in range(0, WIDTH, 14):
        h = random.randint(20, 70)
        pygame.draw.rect(surf, (31, 57, 44), (x, GROUND_Y - h, 14, h))

    # Water line
    pygame.draw.rect(surf, WATER, (0, GROUND_Y, WIDTH, HEIGHT - GROUND_Y))
    for i in range(35):
        x = (i * 41 + tick // 2) % (WIDTH + 90) - 45
        y = GROUND_Y + 20 + (i * 17) % 150
        pygame.draw.line(surf, (67, 119, 164), (x, y), (x + 65, y), 2)

    # Reeds and cattails
    for side in [0, 1]:
        base_x = 0 if side == 0 else WIDTH - 170
        random.seed(10 + side)
        for i in range(35):
            x = base_x + random.randint(0, 180)
            bottom = HEIGHT + random.randint(-60, 20)
            top = random.randint(410, 650)
            lean = random.randint(-35, 35)
            pygame.draw.line(surf, (22, 64, 35), (x, bottom), (x + lean, top), random.randint(3, 6))
            if random.random() < 0.35:
                pygame.draw.ellipse(surf, (90, 45, 22), (x + lean - 7, top - 28, 14, 42))

    # Watch tower silhouette
    tower_x = 815
    pygame.draw.rect(surf, (54, 35, 22), (tower_x + 25, 408, 65, 56), 4)
    pygame.draw.polygon(surf, (29, 31, 42), [(tower_x + 14, 407), (tower_x + 58, 375), (tower_x + 102, 407)])
    pygame.draw.line(surf, (36, 28, 20), (tower_x + 42, 464), (tower_x + 25, HEIGHT), 6)
    pygame.draw.line(surf, (36, 28, 20), (tower_x + 80, 464), (tower_x + 104, HEIGHT), 6)
    pygame.draw.line(surf, (36, 28, 20), (tower_x + 30, 525), (tower_x + 98, 610), 4)
    pygame.draw.line(surf, (36, 28, 20), (tower_x + 98, 525), (tower_x + 30, 610), 4)

    # Subtle watermark from user image during play
    if title_image is not None:
        mini = pygame.transform.smoothscale(title_image, (240, 180))
        mini.set_alpha(28)
        surf.blit(mini, (WIDTH - 252, HEIGHT - 188))


# -----------------------------
# Duck sprite
# -----------------------------

@dataclass
class Duck:
    x: float
    y: float
    vx: float
    vy: float
    scale: int
    color_variant: int
    alive: bool = True
    falling: bool = False
    hit_timer: int = 0
    escaped: bool = False

    @property
    def rect(self) -> pygame.Rect:
        w, h = 42 * self.scale, 30 * self.scale
        return pygame.Rect(int(self.x), int(self.y), w, h)

    def update(self, round_no: int) -> None:
        if self.falling:
            self.vy += 0.34
            self.y += self.vy
            self.x += self.vx * 0.25
            if self.y > HEIGHT + 80:
                self.alive = False
            return

        self.x += self.vx
        self.y += self.vy + math.sin(pygame.time.get_ticks() / 175) * 0.5

        if self.y < 90:
            self.y = 90
            self.vy = abs(self.vy)
        if self.y > GROUND_Y - 110:
            self.y = GROUND_Y - 110
            self.vy = -abs(self.vy)

        # Bounce left/right once or twice; if far outside, it escaped.
        if self.x < -170 or self.x > WIDTH + 170:
            self.escaped = True
            self.alive = False

        # Ducks get slightly more chaotic as rounds rise.
        if random.random() < 0.012 + round_no * 0.001:
            self.vy += random.uniform(-0.7, 0.7)
            self.vy = max(-3.0, min(3.0, self.vy))

    def shoot_down(self) -> None:
        self.falling = True
        self.hit_timer = 20
        self.vy = -3.5
        self.vx *= 0.2

    def draw(self, surf: pygame.Surface, frame: int) -> None:
        sprite = pygame.Surface((42, 30), pygame.SRCALPHA)
        facing_right = self.vx >= 0
        wing_up = (frame // 8) % 2 == 0
        variant = self.color_variant % 3
        head_color = [(22, 121, 62), (36, 76, 150), (112, 60, 153)][variant]
        body_color = [(132, 74, 38), (119, 93, 69), (75, 78, 87)][variant]
        belly_color = [(228, 211, 176), (211, 205, 184), (190, 190, 202)][variant]
        wing_color = [(77, 45, 33), (67, 55, 82), (42, 48, 61)][variant]

        # Pixel-ish duck, drawn at low resolution then scaled up.
        # Body
        pygame.draw.ellipse(sprite, body_color, (10, 12, 24, 13))
        pygame.draw.ellipse(sprite, belly_color, (15, 15, 17, 8))

        # Wing
        if wing_up:
            pygame.draw.polygon(sprite, wing_color, [(16, 14), (8, 1), (22, 9), (25, 17)])
            pygame.draw.polygon(sprite, belly_color, [(15, 13), (10, 5), (20, 10)])
        else:
            pygame.draw.polygon(sprite, wing_color, [(15, 14), (7, 23), (24, 23), (27, 16)])

        # Neck/head
        pygame.draw.rect(sprite, head_color, (28, 8, 7, 7))
        pygame.draw.ellipse(sprite, head_color, (30, 5, 10, 8))
        pygame.draw.rect(sprite, WHITE, (27, 12, 3, 3))
        pygame.draw.rect(sprite, BLACK, (36, 7, 2, 2))
        pygame.draw.polygon(sprite, ORANGE, [(39, 8), (42, 10), (39, 12)])

        # Tail and feet
        pygame.draw.polygon(sprite, BLACK, [(9, 16), (2, 12), (8, 21)])
        pygame.draw.rect(sprite, ORANGE, (20, 24, 6, 2))
        pygame.draw.rect(sprite, ORANGE, (27, 23, 5, 2))

        if not facing_right:
            sprite = pygame.transform.flip(sprite, True, False)

        if self.falling:
            # Rotate as it falls.
            sprite = pygame.transform.rotate(sprite, (frame * 9) % 360)

        scaled = pygame.transform.scale(sprite, (sprite.get_width() * self.scale, sprite.get_height() * self.scale))
        surf.blit(scaled, (int(self.x), int(self.y)))


# -----------------------------
# Main game class
# -----------------------------

class WildWingHunt:
    def __init__(self) -> None:
        pygame.init()
        try:
            pygame.mixer.init()
        except pygame.error:
            pass
        self.fullscreen = "--fullscreen" in sys.argv
        self.screen = pygame.Surface((WIDTH, HEIGHT))
        self.set_display_mode()
        pygame.mouse.set_visible(False)
        self.clock = pygame.time.Clock()
        self.title_image = load_title_image()
        self.big_font = make_font(72)
        self.mid_font = make_font(34)
        self.small_font = make_font(24)
        self.tiny_font = make_font(18)
        self.state = "TITLE"
        self.score = 0
        self.high_score = 0
        self.round_no = 1
        self.targets_seen = 0
        self.hits = 0
        self.shots_left = SHOTS_PER_DUCK
        self.duck: Duck | None = None
        self.message = ""
        self.message_timer = 0
        self.pause_before_next = 0
        self.flash_timer = 0
        self.shot_marks: list[tuple[int, int, int]] = []
        self.frame = 0
        self.spawn_duck_pending = False

    def set_display_mode(self) -> None:
        """Apply windowed or fullscreen display mode while keeping the game at 960x720."""
        flags = getattr(pygame, "SCALED", 0)
        if self.fullscreen:
            flags |= pygame.FULLSCREEN
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT), flags)
        pygame.display.set_caption("Wild Wing Hunt")

    def toggle_fullscreen(self) -> None:
        """Toggle fullscreen mode with F11 or Alt+Enter."""
        self.fullscreen = not self.fullscreen
        self.set_display_mode()
        pygame.mouse.set_visible(False)

    def reset_game(self) -> None:
        self.score = 0
        self.round_no = 1
        self.start_round()
        self.state = "PLAY"

    def start_round(self) -> None:
        self.targets_seen = 0
        self.hits = 0
        self.shots_left = SHOTS_PER_DUCK
        self.duck = None
        self.pause_before_next = 50
        self.message = f"ROUND {self.round_no}"
        self.message_timer = 70
        self.spawn_duck_pending = True

    def spawn_duck(self) -> None:
        """Spawn every bird from one side of the screen and send it across to the opposite side."""
        round_boost = min(self.round_no, 12)

        # Speed varies every target, then rises a little each round.
        speed_min = 2.8 + round_boost * 0.22
        speed_max = 5.3 + round_boost * 0.36
        speed = random.uniform(speed_min, speed_max)

        # A few birds are quick flyers, like the surprise fast birds in old arcade games.
        if random.random() < 0.18:
            speed *= random.uniform(1.15, 1.38)

        # Most birds are normal sized, with occasional smaller far-away birds.
        scale = random.choices([2, 3], weights=[2, 8], k=1)[0]

        # Choose a true side-to-side direction: left-to-right or right-to-left.
        left_to_right = random.random() < 0.5
        edge_buffer = random.randint(90, 185)
        if left_to_right:
            x = -edge_buffer
            target_x = WIDTH + random.randint(120, 260)
        else:
            x = WIDTH + edge_buffer
            target_x = -random.randint(120, 260)

        # Random flight lanes keep the game fair while still changing position every bird.
        lane = random.choices(
            ["high", "middle", "low", "rising", "dropping"],
            weights=[16, 34, 26, 12, 12],
            k=1,
        )[0]

        if lane == "high":
            y = random.randint(80, 170)
            target_y = random.randint(90, 210)
        elif lane == "middle":
            y = random.randint(175, 330)
            target_y = random.randint(150, 360)
        elif lane == "low":
            y = random.randint(GROUND_Y - 185, GROUND_Y - 112)
            target_y = random.randint(GROUND_Y - 195, GROUND_Y - 105)
        elif lane == "rising":
            y = random.randint(GROUND_Y - 145, GROUND_Y - 105)
            target_y = random.randint(95, 240)
        else:  # dropping
            y = random.randint(90, 215)
            target_y = random.randint(GROUND_Y - 210, GROUND_Y - 115)

        # Add small offsets so two birds in the same lane do not fly the exact same line.
        y += random.randint(-18, 18)
        target_y += random.randint(-22, 22)
        y = max(78, min(GROUND_Y - 100, y))
        target_y = max(88, min(GROUND_Y - 100, target_y))

        dx = target_x - x
        dy = target_y - y
        distance = max(1.0, math.hypot(dx, dy))
        vx = (dx / distance) * speed
        vy = (dy / distance) * speed

        # Tiny wobble preserves the arcade feel without turning the duck back around.
        vy += random.uniform(-0.32, 0.32)

        self.duck = Duck(x=x, y=y, vx=vx, vy=vy, scale=scale, color_variant=random.randint(0, 2))
        self.targets_seen += 1
        self.shots_left = SHOTS_PER_DUCK
        self.message = ""

    def finish_target(self, hit: bool) -> None:
        if hit:
            self.hits += 1
            bonus = max(0, self.shots_left) * 250
            round_bonus = self.round_no * 100
            self.score += 1000 + bonus + round_bonus
            self.message = "GOT 'EM!"
            self.message_timer = 45
        else:
            self.message = "FLY AWAY!"
            self.message_timer = 45
        self.pause_before_next = 55
        self.spawn_duck_pending = self.targets_seen < MAX_TARGETS

    def round_done(self) -> bool:
        return self.targets_seen >= MAX_TARGETS and self.duck is None and not self.spawn_duck_pending and self.pause_before_next <= 0

    def handle_click(self, pos: tuple[int, int]) -> None:
        if self.state == "TITLE":
            self.reset_game()
            return
        if self.state == "GAME_OVER":
            self.reset_game()
            return
        if self.state == "ROUND_CLEAR":
            self.round_no += 1
            self.start_round()
            self.state = "PLAY"
            return
        if self.state != "PLAY":
            return
        if self.duck is None or self.duck.falling or self.shots_left <= 0:
            return

        self.shots_left -= 1
        self.flash_timer = 7
        self.shot_marks.append((pos[0], pos[1], 20))

        if self.duck.rect.collidepoint(pos):
            self.duck.shoot_down()
            self.finish_target(True)
        elif self.shots_left <= 0:
            # Last shot missed; duck escapes faster upward.
            self.duck.vy = -2.4
            self.duck.vx *= 1.45
            self.message = "OUT OF SHOTS!"
            self.message_timer = 40

    def update_play(self) -> None:
        if self.message_timer > 0:
            self.message_timer -= 1
            if self.message_timer == 0 and self.message not in [f"ROUND {self.round_no}"]:
                self.message = ""
        if self.flash_timer > 0:
            self.flash_timer -= 1
        self.shot_marks = [(x, y, t - 1) for x, y, t in self.shot_marks if t > 1]

        if self.duck:
            was_alive = self.duck.alive
            escaped_before = self.duck.escaped
            self.duck.update(self.round_no)
            if was_alive and not self.duck.alive:
                escaped = self.duck.escaped or escaped_before
                self.duck = None
                if escaped:
                    self.finish_target(False)
                else:
                    # Falling duck left the screen after a hit.
                    pass

        if self.duck is None:
            if self.pause_before_next > 0:
                self.pause_before_next -= 1
            elif self.spawn_duck_pending:
                self.spawn_duck_pending = False
                self.spawn_duck()
            elif self.targets_seen >= MAX_TARGETS:
                if self.hits >= PASS_TARGETS:
                    self.state = "ROUND_CLEAR"
                    self.high_score = max(self.high_score, self.score)
                    self.message = "ROUND CLEAR!"
                else:
                    self.state = "GAME_OVER"
                    self.high_score = max(self.high_score, self.score)
                    self.message = "GAME OVER"

    def draw_hud(self) -> None:
        # Top-left score panel
        score_rect = pygame.Rect(16, 16, 210, 112)
        draw_panel(self.screen, score_rect)
        draw_text(self.screen, "SCORE", (score_rect.centerx, score_rect.y + 16), self.small_font, YELLOW, center=True)
        draw_text(self.screen, f"{self.score:06d}", (score_rect.centerx, score_rect.y + 52), self.mid_font, WHITE, center=True)
        draw_text(self.screen, f"ROUND {self.round_no}-{min(self.targets_seen + 1, MAX_TARGETS)}", (score_rect.centerx, score_rect.y + 88), self.small_font, GREEN, center=True)

        # Top-right target panel
        target_rect = pygame.Rect(WIDTH - 206, 16, 190, 112)
        draw_panel(self.screen, target_rect)
        draw_text(self.screen, "TARGET", (target_rect.centerx, target_rect.y + 16), self.small_font, RED, center=True)
        pygame.draw.circle(self.screen, GREEN, (target_rect.centerx - 44, target_rect.y + 67), 30, 4)
        pygame.draw.line(self.screen, GREEN, (target_rect.centerx - 44, target_rect.y + 30), (target_rect.centerx - 44, target_rect.y + 104), 3)
        pygame.draw.line(self.screen, GREEN, (target_rect.centerx - 82, target_rect.y + 67), (target_rect.centerx - 6, target_rect.y + 67), 3)
        pygame.draw.circle(self.screen, RED, (target_rect.centerx - 44, target_rect.y + 67), 4)
        draw_text(self.screen, f"{self.hits:02d} / {MAX_TARGETS}", (target_rect.centerx + 40, target_rect.y + 58), self.small_font, WHITE, center=True)

        # Bottom-left shots panel
        shots_rect = pygame.Rect(16, HEIGHT - 96, 176, 76)
        draw_panel(self.screen, shots_rect)
        draw_text(self.screen, "SHOT", (shots_rect.centerx, shots_rect.y + 14), self.small_font, RED, center=True)
        for i in range(SHOTS_PER_DUCK):
            x = shots_rect.x + 32 + i * 38
            color = ORANGE if i < self.shots_left else (52, 52, 58)
            pygame.draw.rect(self.screen, color, (x, shots_rect.y + 42, 16, 27))
            pygame.draw.rect(self.screen, YELLOW if i < self.shots_left else (80, 80, 86), (x + 2, shots_rect.y + 42, 12, 5))
            pygame.draw.rect(self.screen, RED if i < self.shots_left else (45, 45, 50), (x + 1, shots_rect.y + 66, 14, 4))

        # Bottom-right power/speed panel
        power_rect = pygame.Rect(WIDTH - 250, HEIGHT - 96, 234, 76)
        draw_panel(self.screen, power_rect)
        draw_text(self.screen, "POWER", (power_rect.centerx, power_rect.y + 14), self.small_font, BLUE, center=True)
        bar_x, bar_y = power_rect.x + 28, power_rect.y + 45
        pygame.draw.rect(self.screen, (29, 31, 38), (bar_x, bar_y, 178, 26))
        pygame.draw.rect(self.screen, (100, 110, 122), (bar_x, bar_y, 178, 26), 2)
        bars = min(12, 5 + self.round_no)
        for i in range(bars):
            pygame.draw.rect(self.screen, GREEN, (bar_x + 5 + i * 14, bar_y + 5, 10, 16))

        # Hit/miss row
        row_x = WIDTH // 2 - 156
        row_y = HEIGHT - 52
        for i in range(MAX_TARGETS):
            box = pygame.Rect(row_x + i * 32, row_y, 22, 22)
            pygame.draw.rect(self.screen, BLACK, box)
            pygame.draw.rect(self.screen, (78, 89, 104), box, 2)
            if i < self.targets_seen:
                if i < self.hits:
                    pygame.draw.rect(self.screen, GREEN, box.inflate(-6, -6))
                else:
                    pygame.draw.line(self.screen, RED, box.topleft, box.bottomright, 3)
                    pygame.draw.line(self.screen, RED, box.topright, box.bottomleft, 3)

    def draw_crosshair(self) -> None:
        mx, my = pygame.mouse.get_pos()
        radius = 19
        pygame.draw.circle(self.screen, GREEN, (mx, my), radius, 2)
        pygame.draw.line(self.screen, GREEN, (mx - 32, my), (mx - 8, my), 3)
        pygame.draw.line(self.screen, GREEN, (mx + 8, my), (mx + 32, my), 3)
        pygame.draw.line(self.screen, GREEN, (mx, my - 32), (mx, my - 8), 3)
        pygame.draw.line(self.screen, GREEN, (mx, my + 8), (mx, my + 32), 3)
        pygame.draw.circle(self.screen, RED, (mx, my), 3)
        if self.flash_timer:
            pygame.draw.circle(self.screen, WHITE, (mx, my), radius + self.flash_timer * 4, 2)

    def draw_shot_marks(self) -> None:
        for x, y, t in self.shot_marks:
            alpha = min(255, t * 12)
            temp = pygame.Surface((42, 42), pygame.SRCALPHA)
            pygame.draw.line(temp, (255, 255, 255, alpha), (16, 21), (26, 21), 2)
            pygame.draw.line(temp, (255, 255, 255, alpha), (21, 16), (21, 26), 2)
            pygame.draw.circle(temp, (255, 207, 52, alpha), (21, 21), 14, 2)
            self.screen.blit(temp, (x - 21, y - 21))

    def draw_title(self) -> None:
        if self.title_image:
            self.screen.blit(self.title_image, (0, 0))
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 25))
            self.screen.blit(overlay, (0, 0))
        else:
            draw_marsh_background(self.screen, self.frame)
            draw_text(self.screen, "WILD", (WIDTH // 2, 210), self.big_font, YELLOW, center=True)
            draw_text(self.screen, "WING", (WIDTH // 2, 300), self.big_font, WHITE, center=True)
            draw_text(self.screen, "HUNT", (WIDTH // 2, 390), self.big_font, RED, center=True)

        start_rect = pygame.Rect(WIDTH // 2 - 225, HEIGHT - 158, 450, 66)
        pygame.draw.rect(self.screen, BLACK, start_rect)
        pygame.draw.rect(self.screen, YELLOW, start_rect, 4)
        prompt = "CLICK / ENTER TO START"
        if (self.frame // 32) % 2 == 0:
            draw_text(self.screen, prompt, start_rect.center, self.mid_font, GREEN, center=True)
        draw_text(self.screen, "PRESS START", (WIDTH // 2, HEIGHT - 88), self.small_font, YELLOW, center=True)
        draw_text(self.screen, "AIM FAST. SHOOT TRUE. BAG 'EM ALL!", (WIDTH // 2, HEIGHT - 58), self.small_font, YELLOW, center=True)
        draw_text(self.screen, "Mouse aims | Left click shoots | F11 fullscreen | Esc quits", (WIDTH // 2, HEIGHT - 28), self.tiny_font, WHITE, center=True)
        draw_scanlines(self.screen)
        self.draw_crosshair()

    def draw_play(self) -> None:
        draw_marsh_background(self.screen, self.frame, self.title_image)
        if self.duck:
            self.duck.draw(self.screen, self.frame)
        self.draw_shot_marks()
        self.draw_hud()
        if self.message:
            color = GREEN if "GOT" in self.message or "CLEAR" in self.message else YELLOW
            draw_text(self.screen, self.message, (WIDTH // 2, 168), self.big_font, color, center=True)
        draw_scanlines(self.screen)
        self.draw_crosshair()

    def draw_round_clear(self) -> None:
        draw_marsh_background(self.screen, self.frame, self.title_image)
        self.draw_hud()
        panel = pygame.Rect(WIDTH // 2 - 270, HEIGHT // 2 - 130, 540, 260)
        draw_panel(self.screen, panel, "ROUND CLEAR")
        draw_text(self.screen, f"HITS: {self.hits} / {MAX_TARGETS}", (panel.centerx, panel.y + 82), self.mid_font, GREEN, center=True)
        draw_text(self.screen, f"SCORE: {self.score:06d}", (panel.centerx, panel.y + 122), self.mid_font, WHITE, center=True)
        draw_text(self.screen, "CLICK TO START NEXT ROUND", (panel.centerx, panel.y + 182), self.small_font, YELLOW, center=True)
        draw_scanlines(self.screen)
        self.draw_crosshair()

    def draw_game_over(self) -> None:
        if self.title_image:
            self.screen.blit(self.title_image, (0, 0))
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 160))
            self.screen.blit(overlay, (0, 0))
        else:
            draw_marsh_background(self.screen, self.frame)
        panel = pygame.Rect(WIDTH // 2 - 290, HEIGHT // 2 - 156, 580, 312)
        draw_panel(self.screen, panel, "GAME OVER")
        draw_text(self.screen, f"FINAL SCORE: {self.score:06d}", (panel.centerx, panel.y + 94), self.mid_font, WHITE, center=True)
        draw_text(self.screen, f"HIGH SCORE:  {self.high_score:06d}", (panel.centerx, panel.y + 140), self.mid_font, YELLOW, center=True)
        draw_text(self.screen, f"YOU HIT {self.hits} OF {MAX_TARGETS} TARGETS", (panel.centerx, panel.y + 186), self.small_font, GREEN, center=True)
        draw_text(self.screen, "CLICK OR PRESS ENTER TO PLAY AGAIN", (panel.centerx, panel.y + 238), self.small_font, WHITE, center=True)
        draw_scanlines(self.screen)
        self.draw_crosshair()

    def run(self) -> None:
        running = True
        while running:
            self.frame += 1
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_F11 or (event.key == pygame.K_RETURN and event.mod & pygame.KMOD_ALT):
                        self.toggle_fullscreen()
                    elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self.handle_click(pygame.mouse.get_pos())
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.handle_click(event.pos)

            if self.state == "PLAY":
                self.update_play()

            if self.state == "TITLE":
                self.draw_title()
            elif self.state == "PLAY":
                self.draw_play()
            elif self.state == "ROUND_CLEAR":
                self.draw_round_clear()
            elif self.state == "GAME_OVER":
                self.draw_game_over()

            pygame.display.flip()
            self.clock.tick(FPS)

        pygame.mouse.set_visible(True)
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    WildWingHunt().run()
