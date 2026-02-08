import json
import os
import pygame
import random
import sys
import time

import navigation_interface

pygame.init()

class Bot:

    def __init__(self, screen: pygame.surface.Surface, src_file: str, bot_num: int, raise_amount: int, risk_factor: int = 1) -> None:

        self.screen = screen
        self.src_file = src_file
        self.bot_balance_name = "bot_" + str(bot_num) + "_balance" if bot_num >= 0 else "player_balance"

        with open(self.src_file, 'r', encoding="utf-8-sig") as fd:

            data = json.load(fd)
        
            self.balance = data[self.bot_balance_name] #bot_number_balance

        self.hand = [] #both in hand and on table
        self.personal_hand = []
        self.hand_rate = 0
        self.risk_factor = risk_factor
        self.raise_amount = raise_amount

    def __artifitial_delay(self, start: float)-> None:

        end = time.time()

        if end - start < 1:

            time.sleep(1)

    def receive_table(self, cards: list[tuple]):

        print(cards)

        for card in cards:

            self.hand.append(card)

    def receive_personal_cards(self, cards: list[tuple]):
        
        for card in cards:

            self.hand.append(card)
            self.personal_hand.append(card)

    def pay(self, sum: int, skip_delay: bool = False)-> int:

        start = time.time()

        if sum <= self.balance:

            self.balance -= sum

            if skip_delay:
                
                self.__artifitial_delay(start)

            return sum
            
        else:

            full_sum = self.balance
            self.balance = 0
            end = time.time()

            if end - start < 1:

                time.sleep(1)

            return full_sum
        
    def call(self, current_sum: int, skip_delay = False)-> int:

        start = time.time()

        self.hand_rate = rate_hand(evaluate(self.hand))

        fold_factor = 100 - (current_sum / (self.balance * 0.01)) * 10

        roll_choice = random.randint(1, 100)

        roll_choice -= self.hand_rate #negatve values will increase roll_choice and make it more likely to fold

        if roll_choice > fold_factor:

            if skip_delay:
                
                self.__artifitial_delay(start)

            return -2
        
        if roll_choice < self.risk_factor:

            if current_sum + self.raise_amount <= self.balance:

                self.balance -= current_sum + self.raise_amount
                
                if skip_delay:
                
                    self.__artifitial_delay(start)

                return current_sum + self.raise_amount
            
            else:

                full_sum = self.balance
                self.balance = 0

                return full_sum
        
        if current_sum <= self.balance:

            self.balance -= current_sum
            
            if skip_delay:
                
                self.__artifitial_delay(start)

            return current_sum 
            
        else:

            full_sum = self.balance
            self.balance = 0
            
            if skip_delay:
                
                self.__artifitial_delay(start)

            return full_sum
        
    def grant(self, sum: int)-> None:

        self.balance += sum

    def end_game(self)-> None:

        with open(self.src_file, 'rw', encoding="utf-8-sig") as fd:

            data = json.load(fd)
            data[self.bot_balance_name] = self.balance
            json_data = json.dumps(data)
            fd.write(json_data)

    def show_cards(self, positions: tuple[tuple[int, int], ...], cards_size: tuple[int, int])-> None:

        special_cards = {1: "A", 11: "J", 12: "Q", 13: "K"}
        colors = {"clubs": "♣", "diamonds": "♦", "hearts": "♥", "spades": "♠"}

        positions_index = 0
        for card in self.personal_hand:

            card_color = colors[card[0]]
            card_value = str(card[1]) if card[1] not in [1, 11, 12, 13] else special_cards[card[1]]

            pygame.draw.rect(self.screen, "white", pygame.Rect(positions[positions_index], cards_size))

            font = pygame.font.SysFont("Arial", 30)
            font_color = "red" if card_color in ["♦", "♥"] else "black"
            card_value_and_color = font.render(card_value + " " + card_color, False, font_color)
            
            self.screen.blit(card_value_and_color, (positions[positions_index][0] + cards_size[0] / 2 - card_value_and_color.width/2, positions[positions_index][1] + cards_size[1] / 2 - card_value_and_color.height/2))

            pygame.display.flip()

            positions_index += 1

class Player (Bot):
    
    def __init__ (self, screen: pygame.surface.Surface, src_file: str, is_bot = False)-> None:

        self.src_file = src_file
        self.is_bot = is_bot

        super().__init__(screen, src_file, -1, 30)
        super().show_cards(((100,100),(200, 200)), (100, 100))

    def receive_personal_cards(self, cards: list[tuple]):

        super().receive_personal_cards(cards)

    def call(self, current_sum: int, skip_delay = False):

        selector_width = self.screen.get_width() / 5
        selector_height = self.screen.get_height() / 12
        options_size = (selector_width, selector_height)
        offset_left = (self.screen.get_width() / 4) * 3 - selector_width / 2 - 2.5
        offset_top = self.screen.get_height() / 8
        options_start_pos = (offset_left, offset_top * 4)
        options_end_pos = (offset_left, offset_top * 6 - selector_height / 2 - 2.5)

        options_definitions = [ ("fold", lambda : "fold", "left", 30),
                                ("check", lambda : "check", "left", 30),
                                ("raise", lambda : "raise", "left", 30)]
    
        play_options = navigation_interface.Options(options_definitions, options_start_pos, options_end_pos, options_size, self.screen)

        self.screen.fill("black")

        while True:

            card_pos1 = (self.screen.width // 2 - int((self.screen.height // 10) * 1.5), (self.screen.height // 10) * 7)
            card_pos2 = (self.screen.width // 2 + int((self.screen.height // 10) * 0.5), (self.screen.height // 10) * 7)
            super().show_cards((card_pos1,card_pos2), (self.screen.height // 10, self.screen.width // 10))

            play_options.draw_options()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                play_options.draw_options()
            
                if event.type == pygame.KEYDOWN:

                    if event.key == pygame.K_w:

                        play_options.navigate_options(previous=True)

                    if event.key == pygame.K_s:

                        play_options.navigate_options(next=True)

                    if event.key == pygame.K_e:

                        result = play_options.execute_option()

                        if result == "fold":

                            return -2

                        if result == "check":

                            if current_sum <= self.balance:

                                self.balance -= current_sum

                                return current_sum 
            
                            else:
                                
                                full_sum = self.balance
                                self.balance = 0

                                return full_sum

                        if result == "raise":

                            if current_sum + self.raise_amount <= self.balance:

                                self.balance -= current_sum + self.raise_amount

                                return current_sum + self.raise_amount

                            else:
                            
                                full_sum = self.balance
                                self.balance = 0

                                return full_sum

            pygame.display.flip()

       

def hand(hand_values: list[str])-> str:

    if len(hand_values) == 0:

        return "high_card"

    hand_set = set(hand_values)
    possible_hands = {  "royal_flush": True if "royal_flush" in hand_set else False, 
                        "straight_flush": True if "straight" in hand_set and "flush" in hand_set else False, 
                        "four_of_a_kind": True if "four" in hand_set else False, 
                        "full_house": True if "three" in hand_set and "pair" in hand_set else False, 
                        "flush": True if "flush" in hand_set else False, 
                        "straight": True if "straight" in hand_set else False, 
                        "three_of_a_kind": True if "three" in hand_set else False, 
                        "two_pairs": True if len(hand_values) - len([i for i in hand_values if not i == "pair"]) >= 2 else False, 
                        "pair": True if "pair" in hand_set else False}
        
    for highest_hand in possible_hands:

        if possible_hands[highest_hand]:

            return highest_hand
            
    return "high_card"

def evaluate(current_hand: list[tuple[str, int]])-> str:
    
    hand_values = []

    colors = [i for (i, _) in current_hand]
    colors_set = set(colors)
    values = [i for (_, i) in current_hand]
    values.sort()

    

    if len(colors_set) == 1:

        #print("flush check 1")
        #print(colors_set)
        #print(colors)
        hand_values.append("flush")

    else:

        for color in colors_set:

            filtered_colors = [i for i in colors if not i == color]

            if len(filtered_colors) <= 2:

                hand_values.append("flush")
                #print("flush check 2")
                #print(color)
                #print(filtered_colors)
                break

    first_iter = True
    prev_val = 0
    repeat_counter = 1
    straigh_counter = 1
    for val in values:

        if first_iter:

            first_iter = False
            prev_val = val
            continue

        if prev_val < val:

            straigh_counter += 1

            if repeat_counter == 2:

                hand_values.append("pair")

            if repeat_counter == 3:

                hand_values.append("three")

            if repeat_counter == 4:

                hand_values.append("four")

            repeat_counter = 1

        else:

            repeat_counter += 1

            if straigh_counter >= 5:

                hand_values.append("straight")

            if straigh_counter >= 4 and values[0] == 1 and prev_val == 13 and "flush" in hand_values:

                hand_values.append("royal_flush")

            straigh_counter = 1

    return hand(hand_values)    

def evaluate_all(participants: list[tuple[Player|Bot, list[tuple[str, int]]]])-> list[dict]:

    participants_hands = []

    for participant in participants:

        if ("fold", 0) not in participant[1]:

            participants_hands.append({"player": participant[0], "best_hand": evaluate(participant[1])})

    return participants_hands

def rate_hand(hand: str)-> int:

    hand_rates = {  "royal_flush": 20,
                    "straight_flush": 15,
                    "four_of_a_kind": 13,
                    "full_house": 10,
                    "flush": 10,
                    "straight": 10,
                    "three_of_a_kind": 5,
                    "two_pairs": 0,
                    "pair": -5,
                    "high_card": -10}
    
    return hand_rates[hand]