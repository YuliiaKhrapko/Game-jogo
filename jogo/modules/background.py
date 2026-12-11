import pygame

from utils import create_path
from .window import WINDOW_WIDTH, WINDOW_HEIGHT


def load_background(image_name: str) -> pygame.Surface:
    image = pygame.image.load(
        create_path(f"assets/images/{image_name}")
    )

    #масштабуємо із збереженням пропорцій так, щоб картинка повністю закрила вікно
    scale_x = WINDOW_WIDTH / image.get_width()
    scale_y = WINDOW_HEIGHT / image.get_height()

    #беремо більший з двох масштабів
    if scale_x > scale_y:
        scale = scale_x
    else:
        scale = scale_y

    new_size = (round(image.get_width() * scale), round(image.get_height() * scale))
    image = pygame.transform.smoothscale(image, new_size)

    surface = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
    surface.blit(image, (
        (WINDOW_WIDTH - new_size[0]) // 2,
        (WINDOW_HEIGHT - new_size[1]) // 2
    ))
    return surface


game_background = load_background("background.png")
