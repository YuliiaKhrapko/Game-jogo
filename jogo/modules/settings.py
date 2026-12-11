import pygame

from utils import create_path
from .window import window


class Settings:
    def __init__(self, width: int, height: int, x: int, y: int, image_name: str):
        self.WIDTH = width
        self.HEIGHT = height
        self.X = x
        self.Y = y
        self.IMAGE_NAME = image_name

        self.HITBOX = pygame.rect.Rect(
            self.X,
            self.Y,
            self.WIDTH,
            self.HEIGHT
        )

        if self.IMAGE_NAME:
            self.load_image()

    def load_image(self, direction = False):

        self.IMAGE = pygame.image.load(
            create_path(relative_path = f"assets/images/{self.IMAGE_NAME}")
        )

        #масштабуєм картинку до розмірів WIDTH, HEIGHT
        self.IMAGE = pygame.transform.scale(
            self.IMAGE,
            size = (self.WIDTH, self.HEIGHT)
        )

        self.IMAGE = pygame.transform.flip(
            self.IMAGE,
            direction,
            False
        )

    def draw(self):
        window.blit(self.IMAGE, (
            self.HITBOX.x,
            self.HITBOX.y
        ))

    def blit_hitbox(self):

        pygame.draw.rect(
            surface = window,
            rect = self.HITBOX,
            color = (255,0,0),
            width = 2
        )
