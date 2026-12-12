import pygame

from utils import create_path


def load_frames(folder: str, count: int) -> list:
    frames = []

    for number in range(count):
        image = pygame.image.load(
            create_path(f"assets/images/{folder}/{number}.png")
        ).convert_alpha()
        frames.append(image)

    return frames

class BurningUFO:
    #порядок кадрів вогню
    ORDER = (0, 1, 2, 3, 2, 1)   
    DELAY = 6                    

    def __init__(self, x: float, y: float):
        self.X = x
        self.Y = y
        self.FRAMES = load_frames("ufo", 4)
        self.TIMER = 0

    def draw(self, window: pygame.Surface):
        self.TIMER += 1

        step = (self.TIMER // self.DELAY) % len(self.ORDER)
        window.blit(self.FRAMES[self.ORDER[step]], (self.X, self.Y))


class WaterDrop:
    def __init__(self, center_x: float, top_y: float, ground_y: float):
        self.FRAMES = []

        for image in load_frames("drop", 7):
            #обрізаємо порожні краї кадру
            self.FRAMES.append(image.subsurface(image.get_bounding_rect()))

        self.CENTER_X = center_x
        self.TOP_Y = top_y
        self.GROUND_Y = ground_y
        self.TIMER = 0

        #крапля падає по 6 пікселів за кадр, рахуємо скільки кадрів триває падіння
        fall_time = int((ground_y - top_y - self.FRAMES[2].get_height()) / 6)

        self.LAND_START = 110 + fall_time   
        #довжина всього циклу
        self.CYCLE = self.LAND_START + 60   

    def draw(self, window: pygame.Surface):
        self.TIMER = (self.TIMER + 1) % self.CYCLE
        
        #пауза, краплі немає
        if self.TIMER < 40:                  
            return
        
        #маленька крапля на трубі
        if self.TIMER < 70:                  
            image = self.FRAMES[0]
            y = self.TOP_Y

        #більша крапля на трубі
        elif self.TIMER < 110:               
            image = self.FRAMES[1]
            y = self.TOP_Y

        #падає вниз
        elif self.TIMER < self.LAND_START:   
            image = self.FRAMES[2]
            y = self.TOP_Y + (self.TIMER - 110) * 6

        else:                       
            timer = self.TIMER - self.LAND_START

            if timer < 10:
                image = self.FRAMES[3]
            elif timer < 20:
                image = self.FRAMES[4]
            elif timer < 30:
                image = self.FRAMES[5]
            else:
                image = self.FRAMES[6]

            y = self.GROUND_Y - image.get_height()

        window.blit(image, (self.CENTER_X - image.get_width() / 2, y))