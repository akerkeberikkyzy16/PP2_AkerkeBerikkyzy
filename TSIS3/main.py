import pygame
import sys

from racer import Game
from ui import (
    draw_main_menu,
    draw_username_screen,
    draw_game_hud,
    draw_game_over,
    draw_leaderboard,
    draw_settings
)

from persistence import (
    load_settings,
    save_settings,
    load_leaderboard,
    add_score
)


WIDTH = 1000
HEIGHT = 700


def create_fonts():
    return {
        "title": pygame.font.SysFont(
            "arial",
            64,
            bold=True
        ),

        "large": pygame.font.SysFont(
            "arial",
            42,
            bold=True
        ),

        "medium": pygame.font.SysFont(
            "arial",
            28,
            bold=True
        ),

        "small": pygame.font.SysFont(
            "arial",
            20
        )
    }


def main():
    pygame.init()

    screen = pygame.display.set_mode(
        (WIDTH, HEIGHT)
    )

    pygame.display.set_caption(
        "Racer - TSIS 3"
    )

    clock = pygame.time.Clock()

    fonts = create_fonts()

    settings = load_settings()

    leaderboard = load_leaderboard()

    state = "menu"

    username = ""

    game = None

    score_saved = False

    running = True

    while running:

        dt = clock.tick(60) / 1000

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            # =====================================
            # MAIN MENU
            # =====================================

            elif state == "menu":

                buttons = draw_main_menu(
                    screen,
                    fonts
                )

                if buttons[0].clicked(
                    event
                ):
                    username = ""
                    score_saved = False
                    state = "username"

                elif buttons[1].clicked(
                    event
                ):
                    leaderboard = (
                        load_leaderboard()
                    )

                    state = "leaderboard"

                elif buttons[2].clicked(
                    event
                ):
                    state = "settings"

                elif buttons[3].clicked(
                    event
                ):
                    running = False

            # =====================================
            # USERNAME
            # =====================================

            elif state == "username":

                if event.type == pygame.KEYDOWN:

                    if event.key == (
                        pygame.K_BACKSPACE
                    ):
                        username = (
                            username[:-1]
                        )

                    elif event.key == (
                        pygame.K_RETURN
                    ):

                        if username.strip() == "":
                            username = "Player"

                        game = Game(
                            settings
                        )

                        score_saved = False

                        state = "game"

                    elif event.key == (
                        pygame.K_ESCAPE
                    ):
                        state = "menu"

                    else:

                        if len(username) < 15:

                            if event.unicode.isprintable():
                                username += (
                                    event.unicode
                                )

            # =====================================
            # GAME
            # =====================================

            elif state == "game":

                if event.type == (
                    pygame.KEYDOWN
                ):

                    if (
                        event.key
                        == pygame.K_LEFT
                        or event.key
                        == pygame.K_a
                    ):
                        game.player.move_left()

                    elif (
                        event.key
                        == pygame.K_RIGHT
                        or event.key
                        == pygame.K_d
                    ):
                        game.player.move_right()

                    elif event.key == (
                        pygame.K_ESCAPE
                    ):
                        state = "menu"

            # =====================================
            # GAME OVER
            # =====================================

            elif state == "game_over":

                retry, menu = (
                    draw_game_over(
                        screen,
                        fonts,
                        game
                    )
                )

                if retry.clicked(
                    event
                ):
                    game = Game(
                        settings
                    )

                    score_saved = False

                    state = "game"

                elif menu.clicked(
                    event
                ):
                    state = "menu"

            # =====================================
            # LEADERBOARD
            # =====================================

            elif state == "leaderboard":

                back = draw_leaderboard(
                    screen,
                    fonts,
                    leaderboard
                )

                if back.clicked(
                    event
                ):
                    state = "menu"

            # =====================================
            # SETTINGS
            # =====================================

            elif state == "settings":

                (
                    sound_button,
                    color_button,
                    difficulty_button,
                    back_button
                ) = draw_settings(
                    screen,
                    fonts,
                    settings
                )

                # Sound
                if sound_button.clicked(
                    event
                ):

                    settings["sound"] = (
                        not settings["sound"]
                    )

                    save_settings(
                        settings
                    )

                # Car color
                elif color_button.clicked(
                    event
                ):

                    colors = [
                        "red",
                        "blue",
                        "green",
                        "yellow"
                    ]

                    current = colors.index(
                        settings[
                            "car_color"
                        ]
                    )

                    settings[
                        "car_color"
                    ] = colors[
                        (current + 1)
                        % len(colors)
                    ]

                    save_settings(
                        settings
                    )

                # Difficulty
                elif difficulty_button.clicked(
                    event
                ):

                    difficulties = [
                        "easy",
                        "normal",
                        "hard"
                    ]

                    current = difficulties.index(
                        settings[
                            "difficulty"
                        ]
                    )

                    settings[
                        "difficulty"
                    ] = difficulties[
                        (current + 1)
                        % len(difficulties)
                    ]

                    save_settings(
                        settings
                    )

                # Back
                elif back_button.clicked(
                    event
                ):
                    state = "menu"

        # =========================================
        # DRAW / UPDATE
        # =========================================

        if state == "menu":

            draw_main_menu(
                screen,
                fonts
            )

        elif state == "username":

            draw_username_screen(
                screen,
                fonts,
                username
            )

        elif state == "game":

            game.update(dt)

            game.draw(screen)

            draw_game_hud(
                screen,
                fonts,
                game
            )

            if (
                game.game_over
                or game.finished
            ):

                if not score_saved:

                    add_score(
                        username,
                        game.score,
                        game.distance,
                        game.coins
                    )

                    leaderboard = (
                        load_leaderboard()
                    )

                    score_saved = True

                state = "game_over"

        elif state == "leaderboard":

            draw_leaderboard(
                screen,
                fonts,
                leaderboard
            )

        elif state == "settings":

            draw_settings(
                screen,
                fonts,
                settings
            )

        elif state == "game_over":

            draw_game_over(
                screen,
                fonts,
                game
            )

        pygame.display.flip()

    pygame.quit()

    sys.exit()


if __name__ == "__main__":
    main()