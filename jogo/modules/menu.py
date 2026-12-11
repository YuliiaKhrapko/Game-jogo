import pygame

from .window import window, WINDOW_WIDTH, WINDOW_HEIGHT
from .fonts import title_font, button_font

BG_COLOR = (0, 0, 0)
TITLE_COLOR = (255, 255, 255)
BUTTON_COLOR = (255, 255, 255)
BUTTON_HOVER_COLOR = (215, 215, 215)
BUTTON_TEXT_COLOR = (0, 0, 0)

BUTTON_WIDTH = 220
BUTTON_HEIGHT = 40
BUTTON_GAP = 14


class Button:
    def __init__(self, text: str, center_x: int, y: int):
        self.TEXT = text
        self.RECT = pygame.Rect(0, 0, BUTTON_WIDTH, BUTTON_HEIGHT)
        self.RECT.centerx = center_x
        self.RECT.y = y

    def draw(self, mouse_pos):
        hovered = self.RECT.collidepoint(mouse_pos)
        color = BUTTON_HOVER_COLOR if hovered else BUTTON_COLOR

        pygame.draw.rect(window, color, self.RECT)

        text_surface = button_font.render(self.TEXT, True, BUTTON_TEXT_COLOR)
        window.blit(text_surface, text_surface.get_rect(center = self.RECT.center))

    def is_clicked(self, event) -> bool:
        return (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self.RECT.collidepoint(event.pos)
        )

def draw_background():
    window.fill(BG_COLOR)


def show_menu(paused: bool = False) -> bool:

    clock = pygame.time.Clock()

    center_x = WINDOW_WIDTH // 2
    start_y = WINDOW_HEIGHT // 2 - 40

    play_button = Button("RESUME" if paused else "PLAY", center_x, start_y)
    exit_button = Button("EXIT", center_x, start_y + BUTTON_HEIGHT + BUTTON_GAP)

    title_surface = title_font.render("World It Game", True, TITLE_COLOR)
    title_rect = title_surface.get_rect(center = (center_x, start_y - 45))

    while True:
        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                return False

            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    return True
                if event.key == pygame.K_ESCAPE:
                    #у грі Esc закриває меню і продовжує, на старті виходить
                    return paused

            if play_button.is_clicked(event):
                return True

            if exit_button.is_clicked(event):
                return False

        mouse_pos = pygame.mouse.get_pos()

        draw_background()
        window.blit(title_surface, title_rect)
        play_button.draw(mouse_pos)
        exit_button.draw(mouse_pos)

        clock.tick(60)
        pygame.display.flip()
