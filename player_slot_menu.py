import pygame

import navigation_interface
import poker_game
import slot_deletion

pygame.init()

class Player:

    def __init__(self, name: str, src_file: str, balance:int =1000, games_played: int =0) -> None:
        self._name = name
        self.src_file = src_file
        self._balance = balance
        self._games_played = games_played

    def to_slot_str(self) -> str:

        return self._name + "\n" + "Balance: " + str(self._balance) + "     Games played: " + str(self._games_played)
    
    def to_selection_str(self) -> str:

        return "Slot name: " + self._name + "\n" + "Balance: " + str(self._balance) + "\n" + "Games played: " + str(self._games_played)
    
    def change_balance(self, balance_change: int) -> None: #probably deprecated function

        self._balance += balance_change

        if self._balance < 0:

            self._balance = 0

    def count_up(self) -> None:

        self._games_played += 1

def play_slot(screen: pygame.surface.Surface, player_slot_info: Player, player_file: str) -> str:

    selector_width = screen.get_width() / 5
    selector_height = screen.get_height() / 12
    options_size = (selector_width, selector_height)
    offset_left = (screen.get_width() / 4) * 3 - selector_width / 2 - 2.5
    offset_top = screen.get_height() / 8
    options_start_pos = (offset_left, offset_top * 4)
    options_end_pos = (offset_left, offset_top * 6 - selector_height / 2 - 2.5)

    options_definitions = [ ("Play game", poker_game.start_game, "left", 30),
                            ("Delete slot", slot_deletion.delete, "left", 30),
                            ("Back", lambda *_: "start", "left", 30)]
    
    slot_options = navigation_interface.Options(options_definitions, options_start_pos, options_end_pos, options_size, screen)

    while True:

        screen.fill("black")

        font = pygame.font.SysFont("Arial", 30)
        current_player_data = font.render(player_slot_info.to_selection_str(), False, "white")
        width = screen.get_width() / 4
        height = screen.get_height() / 10
        text_position = (width, height * 3)

        screen.blit(current_player_data, text_position)

        slot_options.draw_options()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"

            slot_options.draw_options()
            
            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_w:

                    slot_options.navigate_options(previous=True)

                if event.key == pygame.K_s:

                    slot_options.navigate_options(next=True)

                if event.key == pygame.K_e:

                    result = slot_options.execute_option(screen, player_file)

                    if result == "no delete":

                        continue

                    elif result == "delete":

                        return "start"

                    else:

                        return result

        pygame.display.flip()