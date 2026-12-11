import pygame

from .sprite import Sprite
from .tilemap import map_object

class Hero(Sprite):
    def __init__(self, ch_width:int , ch_height:int , ch_x:int , ch_y:int , ch_image_name:str):
        super().__init__(
            sprite_ch_width = ch_width,
            sprite_ch_height = ch_height,
            sprite_ch_x = ch_x,
            sprite_ch_y = ch_y,
            sprite_ch_image_name = ch_image_name,
        )

        self.MAX_HEARTS = 5
        self.HEARTS = 3

        self.SHIELDS = 0
        self.BATTERIES = 0
        self.BATTERIES_BY_COLOR = {}
        self.KEYS = 0

        #драбина
        self.CLIMBING_SPEED = 3
        self.TOUCHING_LADDER = False
        self.CLIMBING_MOVED = False
        self.CURRENT_LADDER = None
        self.LADDER_COOLDOWN = 0

    def reset(self):
        #повернення героя в початковий стан
        self.HEARTS = 3
        self.SHIELDS = 0
        self.BATTERIES = 0
        self.BATTERIES_BY_COLOR = {}
        self.KEYS = 0

        self.X = 0
        self.Y = 0
        self.HITBOX.x = 0
        self.HITBOX.y = 0

        self.ACTIVITY_GRAVITY = True
        self.ON_GROUND = False
        self.MOVING = False
        self.DIRECTION = "idle"
        self.FACING = "right"

        self.COUNT_JUMP = 0
        self.CAN_JUMP = False
        self.JUMP = False
        self.CAN_MOVE_RIGHT = True
        self.CAN_MOVE_LEFT = True

        self.CLIMBING_LADDER = False
        self.TOUCHING_LADDER = False
        self.CLIMBING_MOVED = False
        self.CURRENT_LADDER = None
        self.LADDER_COOLDOWN = 0

    def hp_heart(self) -> bool:

        if self.HEARTS >= self.MAX_HEARTS:
            return False

        self.HEARTS += 1
        return True

    def take_damage(self) -> bool:
        #спочатку віднімається щит, а якщо щитів немає одне здоров'я
        if self.SHIELDS > 0:
            self.SHIELDS -= 1
            return True

        if self.HEARTS > 0:
            self.HEARTS -= 1
            return True

        return False

    def add_shield(self) -> bool:
        self.SHIELDS += 1
        return True

    def add_battery(self, color: str = None) -> bool:
        self.BATTERIES += 1

        #запам'ятовуємо колір, щоб віднести батарейку відповідному боту
        if color:
            self.BATTERIES_BY_COLOR[color] = self.BATTERIES_BY_COLOR.get(color, 0) + 1

        return True

    def take_battery(self, color: str) -> bool:
        #віддає одну батарейку потрібного кольору
        if self.BATTERIES_BY_COLOR.get(color, 0) <= 0:
            return False

        self.BATTERIES_BY_COLOR[color] -= 1
        self.BATTERIES -= 1
        return True

    def add_key(self) -> bool:
        self.KEYS += 1
        return True

    def collect(self, kind: str) -> bool:

        if kind == "heart":
            return self.hp_heart()

        elif kind == "shield":
            return self.add_shield()

        elif kind == "battery":
            return self.add_battery()

        elif kind == "key":
            return self.add_key()

        return False

    def collision_items(self, list_hitboxes: list, item: str):

        for hitbox in list_hitboxes:
            hitbox: pygame.Rect

            if self.HITBOX.colliderect(hitbox):

                if item == "battery":
                    color = map_object.get_item_property("battery", hitbox, "color")
                    collected = self.add_battery(color)
                else:
                    collected = self.collect(item)

                if collected:
                    map_object.remove_item(item, hitbox)

    def move(self):
        keys_state = pygame.key.get_pressed()

        self.MOVING = False

        #на драбині ліво/право не рухаємось
        if self.CLIMBING_LADDER:
            return

        if keys_state[pygame.K_RIGHT]:
            self.FACING = "right"

            if self.CAN_MOVE_RIGHT:
                self.X += self.STEP
                self.HITBOX.x += self.STEP

                self.DIRECTION = "right"
                self.MOVING = True

        elif keys_state[pygame.K_LEFT]:
            self.FACING = "left"

            if self.CAN_MOVE_LEFT and self.HITBOX.x > 0:
                self.X -= self.STEP
                self.HITBOX.x -= self.STEP

                self.DIRECTION = "left"
                self.MOVING = True

        if self.ON_GROUND:
            if self.MOVING:
                self.animation("running", 6, 7)
            else:
                self.animation("idle", 4, 15)

    def jump(self, list_hitboxes: list):

        keys_state = pygame.key.get_pressed()

        if self.CLIMBING_LADDER:
            return

        if self.CAN_JUMP:

            if keys_state[pygame.K_UP] and self.COUNT_JUMP <= 30:

                self.JUMP = True
                self.ACTIVITY_GRAVITY = False
                self.ON_GROUND = False

                self.Y -= 5
                self.HITBOX.y -= 5

                self.COUNT_JUMP += 1

                #летимо вгору кадр 0 анімації стрибка
                self.show_frame("jump", 0)

                if keys_state[pygame.K_RIGHT]:
                    self.HITBOX.x += 3
                    self.X += 3

                    self.CAN_MOVE_RIGHT = False

                elif keys_state[pygame.K_LEFT] and self.HITBOX.x > 0:
                    self.HITBOX.x -= 3
                    self.X -= 3

                    self.CAN_MOVE_LEFT = False

                self.collision_top(list_hitboxes = list_hitboxes)

            elif self.JUMP:

                self.JUMP = False
                self.CAN_JUMP = False
                self.ACTIVITY_GRAVITY = True

    def stop_climbing(self):
        self.CLIMBING_LADDER = False
        self.CURRENT_LADDER = None
        self.ACTIVITY_GRAVITY = True
        self.CAN_JUMP = False

    def climbing_ladder(self, list_ladders):
        keys_state = pygame.key.get_pressed()

        self.CLIMBING_MOVED = False
        self.TOUCHING_LADDER = False

        if self.LADDER_COOLDOWN > 0:
            self.LADDER_COOLDOWN -= 1

        if not self.CLIMBING_LADDER:

            for ladder in list_ladders:
                ladder: pygame.Rect

                if self.HITBOX.x + self.HITBOX.width / 2 >= ladder.x and self.HITBOX.x + self.HITBOX.width / 2 <= ladder.x + ladder.width:

                    if self.HITBOX.y + self.HITBOX.height > ladder.y and self.HITBOX.y < ladder.y + ladder.height:
                        self.TOUCHING_LADDER = True
                        break

            if self.TOUCHING_LADDER and self.LADDER_COOLDOWN == 0:

                if keys_state[pygame.K_UP]:
                    self.CLIMBING_LADDER = True

                elif keys_state[pygame.K_DOWN] and self.HITBOX.y + self.HITBOX.height < ladder.y + ladder.height:
                    self.CLIMBING_LADDER = True

                if self.CLIMBING_LADDER:
                    self.CURRENT_LADDER = ladder

                    self.ACTIVITY_GRAVITY = False
                    self.JUMP = False
                    self.CAN_JUMP = False
                    self.DIRECTION = "idle"

                    self.HITBOX.x = ladder.x + ladder.width / 2 - self.HITBOX.width / 2
                    self.X = self.HITBOX.x

            if not self.CLIMBING_LADDER:
                return

        ladder = self.CURRENT_LADDER

        if keys_state[pygame.K_UP]:
            self.HITBOX.y -= self.CLIMBING_SPEED
            self.CLIMBING_MOVED = True

            if self.HITBOX.y + self.HITBOX.height < ladder.y:
                self.HITBOX.y = ladder.y - self.HITBOX.height
                self.CLIMBING_MOVED = False

        elif keys_state[pygame.K_DOWN]:
            self.HITBOX.y += self.CLIMBING_SPEED
            self.CLIMBING_MOVED = True
            if self.HITBOX.y + self.HITBOX.height >= ladder.y + ladder.height:
                self.stop_climbing()

                self.HITBOX.y = ladder.y + ladder.height + 1 - self.HITBOX.height
                self.Y = self.HITBOX.y
                return

        self.Y = self.HITBOX.y

        self.animation("climbing", 2, 10, animate = self.CLIMBING_MOVED)

        if self.HITBOX.y + self.HITBOX.height <= ladder.y:

            if keys_state[pygame.K_LEFT] or keys_state[pygame.K_RIGHT]:
                self.stop_climbing()

                self.LADDER_COOLDOWN = 20

hero = Hero(
    ch_width = 45,
    ch_height = 45,
    ch_x = 0,
    ch_y = 0,
    ch_image_name = "hero/idle/0.png",
)
