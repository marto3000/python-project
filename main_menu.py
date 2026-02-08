import pygame
import sys

import navigation_interface

pygame.init() #we probably don't need this in all files

def main_menu(screen: pygame.surface.Surface)-> str:

    selector_width = screen.get_width() / 2
    selector_height = screen.get_height() / 7
    options_size = (selector_width, selector_height)
    offset_left = screen.get_width() / 2 - selector_width / 2 - 2.5
    offset_top = screen.get_height() / 7
    options_start_pos = (offset_left, offset_top * 0.5)
    options_end_pos = (offset_left, offset_top * 6 - selector_height / 2 - 2.5)

    def quit_game() -> str:
        pygame.quit()
        sys.exit()

        return "this is pointless"

    options_definitions = [ ("Start game", lambda: "start", "center", 50),
                            ("Stats", lambda: "stats", "center", 50),
                            ("Settings", lambda: "settings", "center", 50),
                            ("Quit game", quit_game, "center", 50)]

    menu_options = navigation_interface.Options(options_definitions, options_start_pos, options_end_pos, options_size, screen)

    while True:

        screen.fill("black")

        menu_options.draw_options()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            
            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_w:

                    menu_options.navigate_options(previous=True)

                if event.key == pygame.K_s:

                    menu_options.navigate_options(next=True)

                if event.key == pygame.K_e:

                    return menu_options.execute_option()

        pygame.display.flip()