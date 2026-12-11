import pygame

pygame.font.init()

shield_count_font = pygame.font.Font(None, 40)

def render_count(font: pygame.font.Font, count: int, color = (255, 255, 255)) -> pygame.Surface:
    return font.render(f"x {count}", True, color)

title_font = pygame.font.Font(None, 44)
button_font = pygame.font.Font(None, 26)
hud_font = pygame.font.Font(None, 28)
