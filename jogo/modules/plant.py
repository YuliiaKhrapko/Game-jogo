import pygame

from utils import create_path
from .settings import Settings

CYCLE_FRAMES = 180

IDLE_END = 120      
IDLE_FRAMES = (0, 1, 2, 1)
IDLE_FRAME_LENGTH = 15
WINDUP_END = 150  
BITE_END = 165 
WINDUP_FRAME = 3
BITE_FRAME = 4
RECOVER_FRAME = 5


class Plant(Settings):

    def __init__(self, x: int, y: int, flip: bool = False):

        super().__init__(
            width = 50,
            height = 50,
            x = x,
            y = y,
            image_name = "bot_green/0.png"
        )

        #усі кадри завантажуємо один раз
        self.FRAMES = []
        for number in range(6):
            image = pygame.image.load(
                create_path(f"assets/images/bot_green/{number}.png")
            )
            image = pygame.transform.scale(image, (self.WIDTH, self.HEIGHT))
            self.FRAMES.append(pygame.transform.flip(image, flip, False))

        self.TIMER = 0
        self.DAMAGE_DONE = False

    def reset(self):
        self.TIMER = 0
        self.DAMAGE_DONE = False
        self.IMAGE = self.FRAMES[0]

    def frame_at(self, timer: int) -> int:
        if timer < IDLE_END:
            return IDLE_FRAMES[(timer // IDLE_FRAME_LENGTH) % len(IDLE_FRAMES)]

        if timer < WINDUP_END:
            return WINDUP_FRAME

        if timer < BITE_END:
            return BITE_FRAME

        return RECOVER_FRAME

    def update(self, target):

        self.TIMER = (self.TIMER + 1) % CYCLE_FRAMES

        #новий цикл рослина знову може вкусити
        if self.TIMER == 0:
            self.DAMAGE_DONE = False

        frame = self.frame_at(self.TIMER)
        self.IMAGE = self.FRAMES[frame]

        #урон лише на кадрі змикання щелепи і лише раз за цикл
        if frame == BITE_FRAME and not self.DAMAGE_DONE:
            if target.HITBOX.colliderect(self.HITBOX):
                self.DAMAGE_DONE = True
                target.take_damage()

plant_ground = Plant(x = 175, y = 500)
plant_platform = Plant(x = 675, y = 300, flip = True)

plants = [plant_ground, plant_platform]
