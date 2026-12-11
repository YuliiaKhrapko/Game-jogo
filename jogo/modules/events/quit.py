import pygame 

def check_quit(event):

    if event.type == pygame.QUIT:
        return True
    else:
        return False