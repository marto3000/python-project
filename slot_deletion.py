import os
import pygame

import navigation_interface

pygame.init()

def delete(screen: pygame.surface.Surface, player_file: str)-> str:

    selector_width = screen.get_width() / 5
    selector_height = screen.get_height() / 12
    options_size = (selector_width, selector_height)
    offset_left = (screen.get_width() / 4) * 3 - selector_width / 2 - 2.5
    offset_top = screen.get_height() / 8
    options_start_pos = (offset_left, offset_top * 4)
    options_end_pos = (offset_left, offset_top * 6 - selector_height / 2 - 2.5)

    def delete_player_file(player_file: str) -> str:

        os.remove(player_file)
        return "delete"

    options_definitions = [ ("Delete", delete_player_file, "center", 30),
                            ("Don't delete", lambda *_: "no delete", "center", 30)]

    delete_options = navigation_interface.Options(options_definitions, options_start_pos, options_end_pos, options_size, screen)

    while True:

        screen.fill("black")

        font = pygame.font.SysFont("Arial", 50)
        delete_notification = font.render("Are you sure that you\nwant to permanently\ndelete the current\nsave slot progress?", False, "white")
        width = screen.get_width() / 4
        height = screen.get_height() / 10
        text_position = (width, height * 3)

        screen.blit(delete_notification, text_position)

        delete_options.draw_options()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            
            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_w:

                    delete_options.navigate_options(previous=True)

                if event.key == pygame.K_s:

                    delete_options.navigate_options(next=True)

                if event.key == pygame.K_e:

                    return delete_options.execute_option(player_file)

        pygame.display.flip()