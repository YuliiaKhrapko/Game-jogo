import pygame

from .settings import Settings


class Sprite(Settings):
    def __init__(
            self,
            sprite_ch_width: int,
            sprite_ch_height: int,
            sprite_ch_x: int,
            sprite_ch_y: int,
            sprite_ch_image_name: str
        ):

        super().__init__(
            width = sprite_ch_width,
            height = sprite_ch_height,
            x = sprite_ch_x,
            y = sprite_ch_y,
            image_name = sprite_ch_image_name
        )

        self.SPRITE_NAME = sprite_ch_image_name.split("/")[0]

        #гравітація
        self.GRAVITY = 7
        self.ACTIVITY_GRAVITY = True
        self.ON_GROUND = False

        #рух
        self.STEP = 4
        self.MOVING = False
        self.DIRECTION = "idle"
        self.FACING = "right"

        #стрибок
        self.COUNT_JUMP = 0
        self.CAN_JUMP = False
        self.JUMP = False
        self.CAN_MOVE_RIGHT = True
        self.CAN_MOVE_LEFT = True

        #анімація
        self.CURRENT_ANIMATION = ""
        self.COUNT_IMAGE = 0
        self.ANIMATION_TIMER = 0
        self.CURRENT_FLIP = False
        self.FLIP_IMAGE = False
        self.NEW_IMAGE = False

        #драбина
        self.CLIMBING_LADDER = False

    def collision_right(self, list_hitbox: list):

        self.CAN_MOVE_RIGHT = True

        for block_hitbox in list_hitbox:
            block_hitbox: pygame.Rect

            if self.HITBOX.y + 15 > block_hitbox.y and self.HITBOX.y + 15 < block_hitbox.y + block_hitbox.height:

                if self.HITBOX.x + self.HITBOX.width > block_hitbox.x and self.HITBOX.x < block_hitbox.x:

                    self.HITBOX.x -= self.STEP
                    self.X -= self.STEP

                    self.CAN_MOVE_RIGHT = False

    def collision_left(self, hitbox_list: list):

        self.CAN_MOVE_LEFT = True

        for block_hitbox in hitbox_list:
            block_hitbox: pygame.Rect

            if self.HITBOX.y + self.HITBOX.height - 10 < block_hitbox.y + block_hitbox.height and self.HITBOX.y + self.HITBOX.height - 10 > block_hitbox.y:

                if self.HITBOX.x < block_hitbox.x + block_hitbox.width and self.HITBOX.x + self.HITBOX.width > block_hitbox.x + block_hitbox.width:

                    self.X += self.STEP
                    self.HITBOX.x += self.STEP

                    self.CAN_MOVE_LEFT = False

    def gravity(self):

        #на драбині гравітація не діє
        if self.ACTIVITY_GRAVITY and not self.CLIMBING_LADDER:
            self.Y += self.GRAVITY
            self.HITBOX.y += self.GRAVITY

            self.show_frame("jump", 1)

            #інерція
            if self.DIRECTION == "right" and not self.JUMP:
                self.HITBOX.x += 3
                self.X += 3

                self.CAN_MOVE_RIGHT = False

            elif self.DIRECTION == "left" and not self.JUMP and self.HITBOX.x > 0:
                self.HITBOX.x -= 3
                self.X -= 3

                self.CAN_MOVE_LEFT = False

    def collision_bottom(self, list_hitboxes: list):

        self.ON_GROUND = False

        if self.CLIMBING_LADDER:
            return

        for element_hitbox in list_hitboxes:
            element_hitbox: pygame.Rect

            element_hitbox = pygame.Rect(
                element_hitbox.x,
                element_hitbox.y,
                element_hitbox.width,
                1
            )

            if self.HITBOX.colliderect(element_hitbox):

                if self.HITBOX.y + self.HITBOX.height <= element_hitbox.y + self.GRAVITY + 1:
                    self.HITBOX.y = element_hitbox.y + 1 - self.HITBOX.height
                    self.Y = self.HITBOX.y

                self.ACTIVITY_GRAVITY = False
                self.ON_GROUND = True
                self.COUNT_JUMP = 0
                self.CAN_JUMP = True
                self.JUMP = False
                self.DIRECTION = "idle"
                break

        if not self.ON_GROUND and not self.JUMP:
            self.ACTIVITY_GRAVITY = True

    def collision_top(self, list_hitboxes: list):

        if self.CLIMBING_LADDER:
            return

        for element_hitbox in list_hitboxes:
            element_hitbox: pygame.Rect

            element_hitbox = pygame.Rect(
                element_hitbox.x,
                element_hitbox.y + element_hitbox.height,
                element_hitbox.width,
                1
            )

            if self.HITBOX.colliderect(element_hitbox):
                self.ACTIVITY_GRAVITY = True
                self.CAN_JUMP = False
                self.JUMP = False

                break

    def show_frame(self, folder_name: str, frame: int):

        self.FLIP_IMAGE = False

        if self.FACING == "left" and folder_name != "climbing":
            self.FLIP_IMAGE = True

        self.NEW_IMAGE = False

        if self.CURRENT_ANIMATION != folder_name:
            self.NEW_IMAGE = True

        if self.COUNT_IMAGE != frame:
            self.NEW_IMAGE = True

        if self.CURRENT_FLIP != self.FLIP_IMAGE:
            self.NEW_IMAGE = True

        if self.NEW_IMAGE:
            self.CURRENT_ANIMATION = folder_name
            self.COUNT_IMAGE = frame
            self.CURRENT_FLIP = self.FLIP_IMAGE

            self.IMAGE_NAME = f"{self.SPRITE_NAME}/{folder_name}/{frame}.png"
            self.load_image(direction = self.FLIP_IMAGE)

    def animation(self, folder_name: str, frames: int, delay: int, animate: bool = True):

        if self.CURRENT_ANIMATION != folder_name:
            self.ANIMATION_TIMER = 0
            self.show_frame(folder_name, 0)
            return

        if animate:
            self.ANIMATION_TIMER += 1

            if self.ANIMATION_TIMER >= delay:
                self.ANIMATION_TIMER = 0

                if self.COUNT_IMAGE + 1 >= frames:
                    self.show_frame(folder_name, 0)
                else:
                    self.show_frame(folder_name, self.COUNT_IMAGE + 1)

                return

        self.show_frame(folder_name, self.COUNT_IMAGE)
