import json
import os
import pygame

import create_user
import slot_deletion
import navigation_interface
import player_slot_menu

pygame.init()

def load_saves()-> list[dict]:

    # saves = [["slot " + str(i), "player"] for i in range(1, 4)] #maybe tweak this later

    saves = [{"data": "slot " + str(i), "type": "player", "path": "saves/slot_" + str(i) + ".json"} for i in range(1, 4)]

    for i in range(1,4):

        file = saves[i - 1]["path"]

        if not os.path.exists(file):

            saves[i - 1]["data"] = "slot " + str(i) + ": empty"
            saves[i - 1]["type"] = "empty"

        else:

            try:

                with open(file, 'r', encoding="utf-8-sig") as fd:
                
                    data = json.load(fd)
                    if not "player_name" in data or not "player_balance" in data or not "games played" in data or not isinstance(data["player_name"], str) or not isinstance(data["player_balance"], int) or not isinstance(data["games played"], int):

                        saves[i - 1]["data"] = "corrupt data on: " + file
                        saves[i - 1]["type"] = "corrupt"

                    else:

                        #str_data = data["name"] + "\n" + "Balance: " + str(data["balance"]) + "     Games played: " + str(data["games played"])
                        #saves[i - 1][0] = str_data

                        saves[i - 1]["data"] = player_slot_menu.Player(data["player_name"], file, data["player_balance"], data["games played"])

            except json.JSONDecodeError:

                saves[i - 1]["data"] = "corrupt data on: " + file
                saves[i - 1]["type"] = "corrupt"

    return saves

def player_to_str(player: player_slot_menu.Player | str) -> str:

    if isinstance(player, player_slot_menu.Player):

        return player.to_slot_str()
    
    else:

        return player

def handle_player_slot(screen: pygame.surface.Surface, player_slot: dict):

    if player_slot["type"] == "empty":

        return create_user.set_user_name(screen, player_slot["path"])

    elif player_slot["type"] == "corrupt":

        return slot_deletion.delete(screen, player_slot["path"])

    else:

        return player_slot_menu.play_slot(screen, player_slot["data"], player_slot["path"])


def saves_select(screen: pygame.surface.Surface) -> str:

    selector_width = (screen.get_width() / 3) * 2
    selector_height = screen.get_height() / 6
    options_size = (selector_width, selector_height)
    offset_left = screen.get_width() / 2 - selector_width / 2 - 2.5
    offset_top = screen.get_height() / 7
    options_start_pos = (offset_left, offset_top * 0.5)
    options_end_pos = (offset_left, offset_top * 6 - selector_height / 2 - 2.5)

    saves = load_saves()

    options_definitions = [ (player_to_str(saves[0]["data"]), handle_player_slot, "left", 30),
                            (player_to_str(saves[1]["data"]), handle_player_slot, "left", 30),
                            (player_to_str(saves[2]["data"]), handle_player_slot, "left", 30),
                            ("Bot", lambda *_: "bot", "left", 30), # should be saves[3]
                            ("Back", lambda *_: "main_menu", "center", 30)]
    
    saves_options = navigation_interface.Options(options_definitions, options_start_pos, options_end_pos, options_size, screen)

    while True:

        screen.fill("black")

        saves_options.draw_options()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            
            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_w:

                    saves_options.navigate_options(previous=True)

                if event.key == pygame.K_s:

                    saves_options.navigate_options(next=True)

                if event.key == pygame.K_e:

                    current_pos = saves_options.selector.current_pos_index

                    if current_pos == 4:

                        return saves_options.execute_option()
                
                    else:

                        result =  saves_options.execute_option(screen, saves[current_pos])

                        if result == "delete" or result == "no delete":

                            return "start"
                    
                        else:

                            return result


        pygame.display.flip()