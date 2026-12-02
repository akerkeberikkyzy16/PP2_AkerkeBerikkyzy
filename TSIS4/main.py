import json
import os
import sys
import pygame
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS,
    BACKGROUND_COLOR, WHITE, GRAY, RED,
    GREEN, BLUE, YELLOW
)

from game import SnakeGame

from db import (
    initialize_database,
    get_personal_best,
    save_game_result,
    get_leaderboard
)


SETTINGS_FILE = "settings.json"


def load_settings():
    defaults = {
        "snake_color": [70, 220, 100],
        "grid_overlay": True,
        "sound": True
    }

    if not os.path.exists(SETTINGS_FILE):
        save_settings(defaults)
        return defaults.copy()

    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as file:
            settings = json.load(file)
    except (json.JSONDecodeError, OSError):
        settings = defaults.copy()

    for key, value in defaults.items():
        if key not in settings:
            settings[key] = value

    return settings


def save_settings(settings):
    with open(SETTINGS_FILE, "w", encoding="utf-8") as file:
        json.dump(settings, file, indent=4)


class SoundManager:
    def __init__(self, enabled=True):
        self.enabled = enabled
        self.sounds = {}

        if not pygame.mixer.get_init():
            try:
                pygame.mixer.init()
            except pygame.error:
                return

        sound_files = {
            "eat": os.path.join(BASE_DIR, "assets", "eat.wav"),
            "poison": os.path.join(BASE_DIR, "assets", "poison.wav"),
            "powerup": os.path.join(BASE_DIR, "assets", "powerup.wav"),
            "level": os.path.join(BASE_DIR, "assets", "level.wav"),
            "game_over": os.path.join(BASE_DIR, "assets", "game_over.wav"),
            "click": os.path.join(BASE_DIR, "assets", "click.wav")
        }

        for name, path in sound_files.items():
            try:
                self.sounds[name] = pygame.mixer.Sound(path)
            except pygame.error:
                pass

    def set_enabled(self, enabled):
        self.enabled = enabled

    def play(self, name):
        if self.enabled and name in self.sounds:
            self.sounds[name].play()


def create_fonts():
    return {
        "title": pygame.font.SysFont("arial", 60, bold=True),
        "large": pygame.font.SysFont("arial", 38, bold=True),
        "medium": pygame.font.SysFont("arial", 26, bold=True),
        "small": pygame.font.SysFont("arial", 18)
    }


def text(screen, value, font, color, center):
    surface = font.render(str(value), True, color)
    screen.blit(surface, surface.get_rect(center=center))


def button(screen, font, label, rect):
    mouse = pygame.mouse.get_pos()
    color = BLUE if rect.collidepoint(mouse) else (45, 45, 52)

    pygame.draw.rect(screen, color, rect, border_radius=10)
    pygame.draw.rect(screen, WHITE, rect, 2, border_radius=10)
    text(screen, label, font, WHITE, rect.center)


def clicked(event, rect):
    return (
        event.type == pygame.MOUSEBUTTONDOWN
        and event.button == 1
        and rect.collidepoint(event.pos)
    )


def draw_menu(screen, fonts):
    screen.fill(BACKGROUND_COLOR)

    text(screen, "SNAKE", fonts["title"], GREEN, (450, 100))
    text(screen, "TSIS 4", fonts["medium"], GRAY, (450, 150))

    buttons = {
        "play": pygame.Rect(300, 220, 300, 55),
        "leaderboard": pygame.Rect(300, 290, 300, 55),
        "settings": pygame.Rect(300, 360, 300, 55),
        "quit": pygame.Rect(300, 430, 300, 55)
    }

    button(screen, fonts["medium"], "Play", buttons["play"])
    button(screen, fonts["medium"], "Leaderboard", buttons["leaderboard"])
    button(screen, fonts["medium"], "Settings", buttons["settings"])
    button(screen, fonts["medium"], "Quit", buttons["quit"])

    return buttons


def draw_username(screen, fonts, username):
    screen.fill(BACKGROUND_COLOR)

    text(screen, "ENTER USERNAME", fonts["large"], WHITE, (450, 160))

    rect = pygame.Rect(250, 250, 400, 60)
    pygame.draw.rect(screen, (45, 45, 52), rect, border_radius=8)
    pygame.draw.rect(screen, WHITE, rect, 2, border_radius=8)

    value = username if username else "Type your username..."
    color = WHITE if username else GRAY

    text(screen, value, fonts["medium"], color, rect.center)

    text(screen, "Press ENTER to start", fonts["small"], GRAY, (450, 350))
    text(screen, "ESC - Back", fonts["small"], GRAY, (450, 385))


def draw_hud(screen, fonts, game):
    text(screen, f"Score: {game.score}", fonts["small"], WHITE, (100, 35))
    text(screen, f"Level: {game.level}", fonts["small"], YELLOW, (240, 35))
    text(
        screen,
        f"Personal Best: {game.personal_best}",
        fonts["small"],
        GREEN,
        (430, 35)
    )
    text(screen, f"Player: {game.username}", fonts["small"], GRAY, (110, 70))
    text(screen, f"Length: {len(game.snake)}", fonts["small"], GRAY, (300, 70))

    power = game.active_power_text()
    if power:
        text(screen, power, fonts["small"], BLUE, (730, 35))


def draw_game_over(screen, fonts, game):
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 190))
    screen.blit(overlay, (0, 0))

    text(screen, "GAME OVER", fonts["title"], RED, (450, 180))
    text(screen, f"Score: {game.score}", fonts["medium"], WHITE, (450, 260))
    text(
        screen,
        f"Level reached: {game.level}",
        fonts["medium"],
        YELLOW,
        (450, 305)
    )
    text(
        screen,
        f"Personal Best: {game.personal_best}",
        fonts["medium"],
        GREEN,
        (450, 350)
    )

    retry = pygame.Rect(270, 450, 160, 55)
    menu = pygame.Rect(470, 450, 160, 55)

    button(screen, fonts["medium"], "Retry", retry)
    button(screen, fonts["medium"], "Main Menu", menu)

    return retry, menu


def draw_leaderboard(screen, fonts, rows):
    screen.fill(BACKGROUND_COLOR)

    text(screen, "TOP 10 LEADERBOARD", fonts["title"], GREEN, (450, 75))

    for label, x in [
        ("Rank", 80),
        ("Username", 190),
        ("Score", 470),
        ("Level", 600),
        ("Date", 730)
    ]:
        text(screen, label, fonts["small"], GRAY, (x, 145))

    y = 190

    for i, row in enumerate(rows):
        username, score, level, played_at = row
        date = played_at.strftime("%Y-%m-%d") if played_at else "-"

        text(screen, i + 1, fonts["small"], WHITE, (80, y))
        text(screen, username, fonts["small"], WHITE, (190, y))
        text(screen, score, fonts["small"], YELLOW, (470, y))
        text(screen, level, fonts["small"], GREEN, (600, y))
        text(screen, date, fonts["small"], GRAY, (730, y))

        y += 40

    if not rows:
        text(screen, "No scores yet", fonts["medium"], GRAY, (450, 350))

    back = pygame.Rect(350, 610, 200, 50)
    button(screen, fonts["medium"], "Back", back)
    return back


def draw_settings(screen, fonts, settings):
    screen.fill(BACKGROUND_COLOR)

    text(screen, "SETTINGS", fonts["title"], GREEN, (450, 80))

    text(screen, "Snake color", fonts["medium"], WHITE, (200, 200))
    text(
        screen,
        f"Grid: {'ON' if settings['grid_overlay'] else 'OFF'}",
        fonts["medium"],
        WHITE,
        (200, 300)
    )
    text(
        screen,
        f"Sound: {'ON' if settings['sound'] else 'OFF'}",
        fonts["medium"],
        WHITE,
        (200, 400)
    )

    color = pygame.Rect(550, 170, 250, 60)
    grid = pygame.Rect(550, 270, 250, 60)
    sound = pygame.Rect(550, 370, 250, 60)
    save = pygame.Rect(350, 520, 200, 55)

    button(screen, fonts["small"], "Change Color", color)
    button(screen, fonts["small"], "Toggle Grid", grid)
    button(screen, fonts["small"], "Toggle Sound", sound)
    button(screen, fonts["medium"], "Save & Back", save)

    preview = pygame.Rect(815, 180, 40, 40)
    pygame.draw.rect(
        screen,
        tuple(settings["snake_color"]),
        preview,
        border_radius=5
    )

    return color, grid, sound, save


def cycle_color(current):
    colors = [
        [70, 220, 100],
        [70, 150, 255],
        [240, 70, 70],
        [240, 200, 60],
        [180, 90, 230],
        [70, 220, 220]
    ]

    try:
        index = colors.index(current)
    except ValueError:
        index = 0

    return colors[(index + 1) % len(colors)]


def main():
    pygame.init()

    try:
        pygame.mixer.init()
    except pygame.error:
        pass

    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Snake - TSIS 4")

    clock = pygame.time.Clock()
    fonts = create_fonts()

    settings = load_settings()
    sounds = SoundManager(settings["sound"])

    db_available = initialize_database()

    state = "menu"
    username = ""
    game = None
    score_saved = False
    running = True

    while running:
        dt = clock.tick(FPS) / 1000

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif state == "menu":
                buttons = draw_menu(screen, fonts)

                if clicked(event, buttons["play"]):
                    sounds.play("click")
                    username = ""
                    state = "username"

                elif clicked(event, buttons["leaderboard"]):
                    sounds.play("click")
                    state = "leaderboard"

                elif clicked(event, buttons["settings"]):
                    sounds.play("click")
                    state = "settings"

                elif clicked(event, buttons["quit"]):
                    running = False

            elif state == "username":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        state = "menu"
                    elif event.key == pygame.K_BACKSPACE:
                        username = username[:-1]
                    elif event.key == pygame.K_RETURN:
                        username = username.strip()

                        if username:
                            personal_best = (
                                get_personal_best(username)
                                if db_available else 0
                            )

                            game = SnakeGame(
                                settings,
                                username,
                                personal_best
                            )

                            score_saved = False
                            state = "game"
                    elif event.unicode.isprintable():
                        if len(username) < 50:
                            username += event.unicode

            elif state == "game":
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_UP, pygame.K_w):
                        game.set_direction((0, -1))
                    elif event.key in (pygame.K_DOWN, pygame.K_s):
                        game.set_direction((0, 1))
                    elif event.key in (pygame.K_LEFT, pygame.K_a):
                        game.set_direction((-1, 0))
                    elif event.key in (pygame.K_RIGHT, pygame.K_d):
                        game.set_direction((1, 0))
                    elif event.key == pygame.K_ESCAPE:
                        state = "menu"

            elif state == "game_over":
                retry, menu = draw_game_over(screen, fonts, game)

                if clicked(event, retry):
                    sounds.play("click")
                    personal_best = (
                        get_personal_best(username)
                        if db_available else 0
                    )
                    game = SnakeGame(
                        settings,
                        username,
                        personal_best
                    )
                    score_saved = False
                    state = "game"

                elif clicked(event, menu):
                    sounds.play("click")
                    state = "menu"

            elif state == "leaderboard":
                back = draw_leaderboard(
                    screen,
                    fonts,
                    get_leaderboard(10) if db_available else []
                )

                if clicked(event, back):
                    sounds.play("click")
                    state = "menu"

            elif state == "settings":
                color, grid, sound_button, save = draw_settings(
                    screen, fonts, settings
                )

                if clicked(event, color):
                    settings["snake_color"] = cycle_color(
                        settings["snake_color"]
                    )
                    sounds.play("click")

                elif clicked(event, grid):
                    settings["grid_overlay"] = not settings["grid_overlay"]
                    sounds.play("click")

                elif clicked(event, sound_button):
                    settings["sound"] = not settings["sound"]
                    sounds.set_enabled(settings["sound"])
                    sounds.play("click")

                elif clicked(event, save):
                    save_settings(settings)
                    sounds.set_enabled(settings["sound"])
                    sounds.play("click")
                    state = "menu"

        if state == "menu":
            draw_menu(screen, fonts)

        elif state == "username":
            draw_username(screen, fonts, username)

        elif state == "game":
            game.update(dt)

            screen.fill(BACKGROUND_COLOR)
            game.draw(screen)
            draw_hud(screen, fonts, game)

            # Sound detection based on current game state is kept simple:
            # game events are represented visually and database save happens here.
            if game.game_over:
                if not score_saved:
                    if db_available:
                        save_game_result(
                            username,
                            game.score,
                            game.level
                        )
                    score_saved = True
                    sounds.play("game_over")

                state = "game_over"

        elif state == "game_over":
            screen.fill(BACKGROUND_COLOR)
            game.draw(screen)
            draw_hud(screen, fonts, game)
            draw_game_over(screen, fonts, game)

        elif state == "leaderboard":
            draw_leaderboard(
                screen,
                fonts,
                get_leaderboard(10) if db_available else []
            )

        elif state == "settings":
            draw_settings(screen, fonts, settings)

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
