import os
import pygame
import random

import navigation_interface
import roles

pygame.init() #we probably don't need this in all files

class Poker_game:

    def __init__(self, screen: pygame.surface.Surface, src_file: str, is_bot: bool = False)-> None:
        self.screen = screen
        self.src_file = src_file
        self.player = roles.Player(screen, self.src_file, is_bot)
        self.bots = [roles.Bot(screen, self.src_file, i, 30) for i in range(0, 3)]

        self.positions = [{"pos": 0, "player": self.player, "hand": []}]

        bot_pos = 1
        for bot in self.bots:

            self.positions.append({"pos": bot_pos, "player": bot, "hand": []})
            bot_pos +=1
        
        self.dealer_pos = 0
        self.current_player_pos = 1
        self.deck = [(i, j) for i in ["clubs", "hearts", "diamonds", "spades"] for j in range(1, 14)]
        self.small_blind = 1
        self.big_blind = 2

    def __next_player(self)-> None:

        self.current_player_pos += 1
        
        if self.current_player_pos == len(self.positions):

            self.current_player_pos = 0

    def __take_action(self, current_sum: int, player_pos: int, left_players: int)-> tuple[int, int]:

        #print("now betting: " + self.positions[self.current_player_pos]["player"].bot_balance_name)

        new_sum = self.positions[player_pos]["player"].call(current_sum) #for check give 0

        if new_sum == -2:

            self.positions[player_pos]["hand"].append(("fold", 0))
            left_players -= 1
            return (current_sum, left_players)
        
        if new_sum > current_sum:

            return (new_sum, left_players)
        
        return (current_sum, left_players)
    
    def __bet_round(self, players_left: int, overal_bet: int, current_sum: int, last_player_checks: bool = False)-> tuple[bool, int, int]:#the bool is if one person left won

        starter_payment_count = 0
        payment_players_skip = 1 if last_player_checks else 0
        while starter_payment_count < players_left - payment_players_skip:

            starter_payment_count += 1

            if starter_payment_count == players_left - 1 and last_player_checks:

                current_sum = 0
                last_player_checks = False

            new_current_sum, new_players_left = self.__take_action(current_sum, self.current_player_pos, players_left)

            if new_current_sum > current_sum:

                last_player_checks = False
                current_sum = new_current_sum
                starter_payment_count = 0

            if new_players_left == players_left:

                overal_bet += current_sum

            self.__next_player()

            if players_left == 1:

                for winner in self.positions:

                    if not ("fold", 0) in winner["hand"]:

                        winner["player"].grant(overal_bet)

                        #something something we got a winner

                        return (True, overal_bet, players_left)
                    
        return (False, overal_bet, players_left)

    def game(self)-> None:

        overal_bet = 0

        if self.player.balance == 0:

            #something something cant play because no money

            return

        players_left = 0

        for i in self.positions:

            if i["player"].balance > 0:

                players_left += 1

        if players_left == 1:

            #something something player wins something something bots got no money

            return

        random.shuffle(self.deck)

        overal_bet += self.positions[self.current_player_pos]["player"].pay(self.small_blind)
        self.__next_player()
        overal_bet += self.positions[self.current_player_pos]["player"].pay(self.big_blind)
        self.__next_player()

        cards_pos = 0

        for _ in range(0,2):

            for i in self.positions:

                if i["player"].balance > 0:

                    i["player"].receive_personal_cards([self.deck[cards_pos]])
                    i["hand"].append(self.deck[cards_pos])
                    cards_pos += 1

        current_sum = self.big_blind

        one_winner, overal_bet, players_left = self.__bet_round(players_left, overal_bet, current_sum, True)

        if one_winner:

            return

        for i in self.positions: #first 3 cards

            if i["player"].balance > 0:

                i["player"].receive_table([self.deck[cards_pos], self.deck[cards_pos + 1], self.deck[cards_pos + 2]])
                i["hand"].append(self.deck[cards_pos])
                i["hand"].append(self.deck[cards_pos + 1])
                i["hand"].append(self.deck[cards_pos + 2])
        
        cards_pos += 3

        self.current_player_pos = self.dealer_pos
        self.__next_player()

        one_winner, overal_bet, players_left = self.__bet_round(players_left, overal_bet, 0)

        if one_winner:

            return

        for i in self.positions: #4th card

            if i["player"].balance > 0:

                i["player"].receive_table([self.deck[cards_pos]])
                i["hand"].append(self.deck[cards_pos])
        
        cards_pos += 1

        self.current_player_pos = self.dealer_pos
        self.__next_player()

        one_winner, overal_bet, players_left = self.__bet_round(players_left, overal_bet, 0)

        if one_winner:

            return

        for i in self.positions: #5th card

            if i["player"].balance > 0:

                i["player"].receive_table([self.deck[cards_pos]])
                i["hand"].append(self.deck[cards_pos])
        
        cards_pos += 1

        self.current_player_pos = self.dealer_pos
        self.__next_player()

        one_winner, overal_bet, players_left = self.__bet_round(players_left, overal_bet, 0)

        if one_winner:

            return
        
        winners = roles.evaluate_all([(i["player"], i["hand"]) for i in self.positions])

        #print(winners)
        #for i in self.positions:
        #    print(i["hand"])

        award = overal_bet//len(winners)
        leftover_award = overal_bet%len(winners)
        got_leftover = False

        for winner in winners:

            winner["player"].grant(award)

            if not got_leftover:

                winner["player"].grant(leftover_award)
                got_leftover = True

        for participant in self.positions:

            #with open(self.src_file, 'rw', encoding="utf-8-sig") as fd:

            participant["player"].end_game()

        

        

    
        
        

def start_game(screen: pygame.surface.Surface, src_file: str)-> str:

    new_game = Poker_game(screen, src_file)
    new_game.game()

    selector_width = screen.get_width() / 2
    selector_height = screen.get_height() / 7
    options_size = (selector_width, selector_height)
    offset_left = screen.get_width() / 2 - selector_width / 2 - 2.5
    offset_top = screen.get_height() / 7
    options_start_pos = (offset_left, offset_top * 0.5)
    options_end_pos = (offset_left, offset_top * 6 - selector_height / 2 - 2.5)

    options_definitions = [ ("Start game", lambda: "start", "center", 50),
                            ("Stats", lambda: "stats", "center", 50),
                            ("Settings", lambda: "settings", "center", 50)]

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