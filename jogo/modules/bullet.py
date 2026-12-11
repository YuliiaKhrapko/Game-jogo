import pygame

from .settings import Settings
from .window import WINDOW_WIDTH


class Bullet(Settings):
    def __init__(self, x: int, y: int, direction: str):

        super().__init__(
            width = 20,
            height = 7,
            x = x,
            y = y,
            image_name = "robot/bullet.png"
        )

        self.DIRECTION = direction
        self.STEP = 6

        #пуля з'являється біля дула
        if self.DIRECTION == "left":
            self.load_image(direction = True)
            self.HITBOX.right = x
        else:
            self.HITBOX.left = x

        self.HITBOX.centery = y

    def move(self):

        if self.DIRECTION == "right":
            self.HITBOX.x += self.STEP
        else:
            self.HITBOX.x -= self.STEP

    def is_outside(self):
        return self.HITBOX.right < 0 or self.HITBOX.left > WINDOW_WIDTH
