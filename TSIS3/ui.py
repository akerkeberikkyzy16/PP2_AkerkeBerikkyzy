import pygame


WHITE = (255, 255, 255)
BLACK = (20, 20, 25)
GRAY = (160, 160, 170)
DARK_GRAY = (40, 40, 45)
RED = (220, 60, 60)
BLUE = (60, 120, 240)
GREEN = (60, 190, 100)
YELLOW = (240, 200, 60)


class Button:
    def __init__(
        self,
        text,
        x,
        y,
        width,
        height
    ):
        self.text = text

        self.rect = pygame.Rect(
            x,
            y,
            width,
            height
        )

    def draw(self, screen, font):
        mouse_pos = pygame.mouse.get_pos()

        if self.rect.collidepoint(
            mouse_pos
        ):
            color = BLUE
        else:
            color = DARK_GRAY

        pygame.draw.rect(
            screen,
            color,
            self.rect,
            border_radius=10
        )

        pygame.draw.rect(
            screen,
            WHITE,
            self.rect,
            2,
            border_radius=10
        )

        text_surface = font.render(
            self.text,
            True,
            WHITE
        )

        text_rect = text_surface.get_rect(
            center=self.rect.center
        )

        screen.blit(
            text_surface,
            text_rect
        )

    def clicked(self, event):
        return (
            event.type
            == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self.rect.collidepoint(
                event.pos
            )
        )


def draw_text(
    screen,
    text,
    font,
    color,
    x,
    y,
    center=False
):
    surface = font.render(
        str(text),
        True,
        color
    )

    rect = surface.get_rect()

    if center:
        rect.center = (
            x,
            y
        )
    else:
        rect.topleft = (
            x,
            y
        )

    screen.blit(
        surface,
        rect
    )


def draw_main_menu(
    screen,
    fonts
):
    screen.fill(BLACK)

    draw_text(
        screen,
        "RACER",
        fonts["title"],
        RED,
        500,
        100,
        center=True
    )

    draw_text(
        screen,
        "Advanced Driving",
        fonts["medium"],
        GRAY,
        500,
        160,
        center=True
    )

    buttons = [
        Button(
            "Play",
            350,
            230,
            300,
            55
        ),
        Button(
            "Leaderboard",
            350,
            300,
            300,
            55
        ),
        Button(
            "Settings",
            350,
            370,
            300,
            55
        ),
        Button(
            "Quit",
            350,
            440,
            300,
            55
        )
    ]

    for button in buttons:
        button.draw(
            screen,
            fonts["medium"]
        )

    return buttons


def draw_username_screen(
    screen,
    fonts,
    username
):
    screen.fill(BLACK)

    draw_text(
        screen,
        "ENTER YOUR NAME",
        fonts["large"],
        WHITE,
        500,
        150,
        center=True
    )

    box = pygame.Rect(
        300,
        250,
        400,
        60
    )

    pygame.draw.rect(
        screen,
        DARK_GRAY,
        box,
        border_radius=10
    )

    pygame.draw.rect(
        screen,
        WHITE,
        box,
        2,
        border_radius=10
    )

    if username:
        text = username
        color = WHITE
    else:
        text = "Type your name..."
        color = GRAY

    draw_text(
        screen,
        text,
        fonts["medium"],
        color,
        320,
        265
    )

    draw_text(
        screen,
        "Press ENTER to start",
        fonts["small"],
        GRAY,
        500,
        350,
        center=True
    )


def draw_game_hud(
    screen,
    fonts,
    game
):
    # Score
    draw_text(
        screen,
        f"Score: {game.score}",
        fonts["small"],
        WHITE,
        20,
        15
    )

    # Coins
    draw_text(
        screen,
        f"Coins: {game.coins}",
        fonts["small"],
        YELLOW,
        20,
        45
    )

    # Distance
    draw_text(
        screen,
        f"Distance: {int(game.distance)} m",
        fonts["small"],
        WHITE,
        20,
        75
    )

    # Remaining distance
    remaining = max(
        0,
        int(
            3000 - game.distance
        )
    )

    draw_text(
        screen,
        f"Finish: {remaining} m",
        fonts["small"],
        WHITE,
        20,
        105
    )

    # Lives
    draw_text(
        screen,
        f"Lives: {game.lives}",
        fonts["small"],
        RED,
        20,
        135
    )

    # Nitro
    if game.player.nitro_active:
        draw_text(
            screen,
            f"NITRO: {game.player.nitro_timer:.1f}s",
            fonts["small"],
            BLUE,
            760,
            20
        )

    # Shield
    if game.player.shield:
        draw_text(
            screen,
            "SHIELD ACTIVE",
            fonts["small"],
            (80, 220, 255),
            730,
            50
        )

    draw_text(
        screen,
        "← → / A D",
        fonts["small"],
        GRAY,
        20,
        650
    )


def draw_game_over(
    screen,
    fonts,
    game
):
    overlay = pygame.Surface(
        screen.get_size(),
        pygame.SRCALPHA
    )

    overlay.fill(
        (0, 0, 0, 180)
    )

    screen.blit(
        overlay,
        (0, 0)
    )

    if game.finished:
        title = "FINISH!"
        title_color = GREEN
    else:
        title = "GAME OVER"
        title_color = RED

    draw_text(
        screen,
        title,
        fonts["title"],
        title_color,
        500,
        160,
        center=True
    )

    draw_text(
        screen,
        f"Score: {game.score}",
        fonts["medium"],
        WHITE,
        500,
        250,
        center=True
    )

    draw_text(
        screen,
        f"Distance: {int(game.distance)} m",
        fonts["medium"],
        WHITE,
        500,
        295,
        center=True
    )

    draw_text(
        screen,
        f"Coins: {game.coins}",
        fonts["medium"],
        YELLOW,
        500,
        340,
        center=True
    )

    retry = Button(
        "Retry",
        300,
        450,
        180,
        55
    )

    menu = Button(
        "Main Menu",
        520,
        450,
        180,
        55
    )

    retry.draw(
        screen,
        fonts["medium"]
    )

    menu.draw(
        screen,
        fonts["medium"]
    )

    return retry, menu


def draw_leaderboard(
    screen,
    fonts,
    leaderboard
):
    screen.fill(BLACK)

    draw_text(
        screen,
        "LEADERBOARD",
        fonts["title"],
        RED,
        500,
        70,
        center=True
    )

    draw_text(
        screen,
        "Rank",
        fonts["small"],
        GRAY,
        140,
        150
    )

    draw_text(
        screen,
        "Name",
        fonts["small"],
        GRAY,
        250,
        150
    )

    draw_text(
        screen,
        "Score",
        fonts["small"],
        GRAY,
        550,
        150
    )

    draw_text(
        screen,
        "Distance",
        fonts["small"],
        GRAY,
        700,
        150
    )

    y = 200

    for index, entry in enumerate(
        leaderboard[:10]
    ):
        draw_text(
            screen,
            index + 1,
            fonts["small"],
            WHITE,
            140,
            y
        )

        draw_text(
            screen,
            entry.get(
                "name",
                "Unknown"
            ),
            fonts["small"],
            WHITE,
            250,
            y
        )

        draw_text(
            screen,
            entry.get(
                "score",
                0
            ),
            fonts["small"],
            YELLOW,
            550,
            y
        )

        draw_text(
            screen,
            f'{entry.get("distance", 0)} m',
            fonts["small"],
            WHITE,
            700,
            y
        )

        y += 40

    if not leaderboard:
        draw_text(
            screen,
            "No scores yet",
            fonts["medium"],
            GRAY,
            500,
            300,
            center=True
        )

    back = Button(
        "Back",
        400,
        600,
        200,
        50
    )

    back.draw(
        screen,
        fonts["medium"]
    )

    return back


def draw_settings(
    screen,
    fonts,
    settings
):
    screen.fill(BLACK)

    draw_text(
        screen,
        "SETTINGS",
        fonts["title"],
        RED,
        500,
        80,
        center=True
    )

    draw_text(
        screen,
        f"Sound: {'ON' if settings['sound'] else 'OFF'}",
        fonts["medium"],
        WHITE,
        250,
        200
    )

    draw_text(
        screen,
        f"Car color: {settings['car_color'].upper()}",
        fonts["medium"],
        WHITE,
        250,
        300
    )

    draw_text(
        screen,
        f"Difficulty: {settings['difficulty'].upper()}",
        fonts["medium"],
        WHITE,
        250,
        400
    )

    sound = Button(
        "Toggle Sound",
        600,
        190,
        220,
        55
    )

    color = Button(
        "Change Color",
        600,
        290,
        220,
        55
    )

    difficulty = Button(
        "Change Difficulty",
        600,
        390,
        220,
        55
    )

    back = Button(
        "Back",
        400,
        520,
        200,
        55
    )

    sound.draw(
        screen,
        fonts["small"]
    )

    color.draw(
        screen,
        fonts["small"]
    )

    difficulty.draw(
        screen,
        fonts["small"]
    )

    back.draw(
        screen,
        fonts["small"]
    )

    return (
        sound,
        color,
        difficulty,
        back
    )