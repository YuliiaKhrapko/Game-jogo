import pygame
from .settings import Settings
from .fonts import hud_font
from .window import window
class StaticBot(Settings):

    def __init__(self, x: int, y: int, color: str):

        super().__init__(
            width = 50,
            height = 50,
            x = x,
            y = y,
            image_name = f"robot_{color}/0.png"
        )

        self.COLOR = color
        self.POWERED = False
        self.MESSAGE_TIMER = 0

    def reset(self):
        self.POWERED = False
        self.MESSAGE_TIMER = 0

    def try_receive(self, hero) -> bool:
        #бот приймає батарейку лише свого кольору і лише один раз
        if self.POWERED:
            return False

        if not hero.HITBOX.colliderect(self.HITBOX):
            return False

        if not hero.take_battery(self.COLOR):
            return False

        self.POWERED = True
        self.MESSAGE_TIMER = 150
        return True

    def draw(self):
        super().draw()

        if self.MESSAGE_TIMER > 0:
            self.MESSAGE_TIMER -= 1
            text = hud_font.render("Батарейку отримано!",
                                    True,
                                    (120, 255, 120)
                                    )
            
            rect = text.get_rect(midbottom=(self.HITBOX.centerx, self.HITBOX.top - 10))

            window.blit(text, rect)

#синій бот на платформі, червоний на землі біля терміналів
blue_bot = StaticBot(x = 1150, y = 300, color = "blue")
red_bot = StaticBot(x = 1200, y = 500, color = "red")

bots = [blue_bot, red_bot]

def all_bots_powered() -> bool:
    return all(bot.POWERED for bot in bots)
