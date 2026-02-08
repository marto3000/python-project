import pygame
import sys

import navigation_interface

pygame.init()

def settings(screen: pygame.surface.Surface) -> str:

    selector_width = screen.get_width() / 2
    selector_height = screen.get_height() / 7
    options_size = (selector_width, selector_height)
    offset_left = screen.get_width() / 2 - selector_width / 2 - 2.5
    offset_top = screen.get_height() / 7
    options_start_pos = (offset_left, offset_top * 0.5)
    options_end_pos = (offset_left, offset_top * 6 - selector_height / 2 - 2.5)

    def quit_game() -> None:
        pygame.quit()
        sys.exit()

    options_definitions = [ ("Start game", lambda: "start", "center", 50),
                            ("Main_menu", lambda: "main_menu", "center", 50),
                            ("Settings", lambda: "settings", "center", 50),
                            ("Quit game", quit_game, "center", 50)]

    settings_options = navigation_interface.Options(options_definitions, options_start_pos, options_end_pos, options_size, screen)

    while True:
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"

        screen.fill("black")

        settings_options.draw_options()

        keys = pygame.key.get_pressed()

        if keys[pygame.K_w]:

            settings_options.navigate_options(previous=True)

        else:

            settings_options.release_key(previous=True)

        if keys[pygame.K_s]:

            settings_options.navigate_options(next=True)

        else:

            settings_options.release_key(next=True)

        if keys[pygame.K_e]:

            if settings_options.enter_key_released:

                return settings_options.execute_option()

        else:

            settings_options.release_key(enter=True)

        pygame.display.flip()