import pygame

import main_menu
import settings
import saves_select

pygame.init()

screen = pygame.display.set_mode((1280, 720))

result = "main_menu"

while True:

    if result == "main_menu" :
        
        result = main_menu.main_menu(screen)

        continue
    
    if result == "start":

        result = saves_select.saves_select(screen)

        continue

    if result == "settings":

        result = settings.settings(screen)

        continue
    
    break

pygame.quit()