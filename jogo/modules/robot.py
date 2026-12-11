import pygame

from .sprite import Sprite
from .bullet import Bullet


class Robot(Sprite):
    def __init__(
            self,
            ch_width: int,
            ch_height: int,
            ch_x: int,
            ch_y: int,
            ch_image_name: str,
            range_left: int,
            range_right: int,
            speed: int = 2,
            shoot_interval: int = 3000
        ):

        super().__init__(
            sprite_ch_width = ch_width,
            sprite_ch_height = ch_height,
            sprite_ch_x = ch_x,
            sprite_ch_y = ch_y,
            sprite_ch_image_name = ch_image_name
        )

        #діапазон переміщення
        self.STEP = speed
        self.RANGE_LEFT = range_left
        self.RANGE_RIGHT = range_right
        self.FACING = "left"

        #вистріл
        self.SHOOT_INTERVAL = shoot_interval
        self.LAST_SHOT = None
        self.BULLETS = []

        #стартова позиція (для скидання гри)
        self.START_X = self.HITBOX.x
        self.START_Y = self.HITBOX.y

    def reset(self):
        self.HITBOX.x = self.START_X
        self.HITBOX.y = self.START_Y
        self.X = self.HITBOX.x
        self.Y = self.HITBOX.y

        self.FACING = "left"
        self.LAST_SHOT = None
        self.BULLETS = []

    def shift_timers(self, paused_ms: int):
        #після паузи (меню по Esc) зсуваємо таймер пострілу, щоб робот не стріляв одразу
        if self.LAST_SHOT is not None:
            self.LAST_SHOT += paused_ms

    def move(self):

        self.animation("attack", 5, 8)

        if self.FACING == "right":
            self.HITBOX.x += self.STEP

            if self.HITBOX.right >= self.RANGE_RIGHT:
                self.HITBOX.right = self.RANGE_RIGHT
                self.FACING = "left"

        else:
            self.HITBOX.x -= self.STEP

            if self.HITBOX.left <= self.RANGE_LEFT:
                self.HITBOX.left = self.RANGE_LEFT
                self.FACING = "right"

        self.X = self.HITBOX.x

    def shoot(self):

        now = pygame.time.get_ticks()

        #перший вистріл через інтервал після появи
        if self.LAST_SHOT is None:
            self.LAST_SHOT = now
            return

        if now - self.LAST_SHOT < self.SHOOT_INTERVAL:
            return

        self.LAST_SHOT = now

        #дуло зброї спереду бота 
        muzzle_y = self.HITBOX.y + int(self.HITBOX.height * 0.55)

        if self.FACING == "right":
            self.BULLETS.append(Bullet(self.HITBOX.right, muzzle_y, "right"))
        else:
            self.BULLETS.append(Bullet(self.HITBOX.left, muzzle_y, "left"))

    def collision_bullets(self, target, list_hitboxes: list):

        for bullet in self.BULLETS[:]:
            bullet.move()

            if bullet.is_outside():
                self.BULLETS.remove(bullet)

            #зіткнення пулі з персонажем мінус щит або здоров'я
            elif bullet.HITBOX.colliderect(target.HITBOX):
                target.take_damage()
                self.BULLETS.remove(bullet)

            #пуля зупиняється об блоки
            elif bullet.HITBOX.collidelist(list_hitboxes) != -1:
                self.BULLETS.remove(bullet)

    def draw(self):
        super().draw()

        for bullet in self.BULLETS:
            bullet.draw()

robot = Robot(
    ch_width = 45,
    ch_height = 50,
    ch_x = 600,
    ch_y = 501,
    ch_image_name = "robot/attack/0.png",
    range_left = 300,
    range_right = 650,
    speed = 2,
    shoot_interval = 3000
)
