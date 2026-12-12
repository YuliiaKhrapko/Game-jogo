import pytmx
import pygame

from utils import create_path
from .window import window
from .decor import BurningUFO, WaterDrop

#id об'єктів шару "декорація"
UFO_OBJECT_ID = 26
DROP_OBJECT_ID = 29

ITEM_LAYERS = {
    "heart":   ("шар сердець",   "колізія сердець"),
    "shield":  ("шар щит",       "колізія щит"),
    "key":     ("шар ключів",    "колізія ключів"),
    "battery": ("шар батарейок", "колізія батарейок"),
}

class Map:
    def __init__(self, tile_map):
        self.TILE_MAP_NAME = tile_map
        self.TILEMAP = pytmx.load_pygame(
            create_path(relative_path = f"tilemaps/{tile_map}")
        )

        self.REMOVED_ITEMS_HITBOXES: list[tuple] = []

        self.SHOW_ITEMS_HITBOXES = True

        self.ANIMATED_DECOR = None

    def reset(self):
        #перезавантажуємо карту, щоб повернути зібрані серця/щити/ключі/батарейки
        self.TILEMAP = pytmx.load_pygame(
            create_path(relative_path = f"tilemaps/{self.TILE_MAP_NAME}")
        )
        self.REMOVED_ITEMS_HITBOXES = []

    def blit_map(self):
        layers = self.TILEMAP.visible_tile_layers

        for layer_id in layers:
            layer = self.TILEMAP.layers[layer_id]

            for x, y, cell in layer:
                if cell:
                    image_map = self.TILEMAP.get_tile_image_by_gid(cell)

                    if image_map:
                        window.blit(image_map,(
                            x * self.TILEMAP.tilewidth + (self.TILEMAP.tilewidth - image_map.get_width()) // 2,
                            y * self.TILEMAP.tileheight + self.TILEMAP.tileheight - image_map.get_height()
                        ))

    def blit_hitboxes_map(self):

        hitboxes_layer = self.TILEMAP.get_layer_by_name("колізія блоків")

        for hitbox in hitboxes_layer:

            block_hitbox = pygame.Rect(
                hitbox.x,
                hitbox.y,
                hitbox.width,
                hitbox.height
            )

            pygame.draw.rect(
                surface = window,
                rect = block_hitbox,
                color = (255, 0, 0),
                width = 2
            )
            
        hitboxes_layer_ladder = self.TILEMAP.get_layer_by_name("колізія драбини")

        for hitbox in hitboxes_layer_ladder:

            ladder_hitbox = pygame.Rect(
                hitbox.x,
                hitbox.y,
                hitbox.width,
                hitbox.height
            )

            pygame.draw.rect(
                surface = window,
                rect = ladder_hitbox,
                color = (255, 0, 0),
                width = 2
            )

    def create_ladders(self):
        create_ladders_layer = self.TILEMAP.get_layer_by_name("колізія драбини")
        list_ladders = []
        if create_ladders_layer:
            for hitbox in create_ladders_layer:
                ladder_rect = pygame.Rect(
                    hitbox.x,
                    hitbox.y,
                    hitbox.width,
                    hitbox.height
                )

                list_ladders.append(ladder_rect)

        return list_ladders

    def create_hitboxes(self, layer_name):

        create_hitboxes_layer = self.TILEMAP.get_layer_by_name(layer_name)

        list_hitboxes = []

        for hitbox in create_hitboxes_layer:

            hitbox_rect = pygame.Rect(
                hitbox.x,
                hitbox.y,
                hitbox.width,
                hitbox.height
            )

            if (layer_name, hitbox_rect.x, hitbox_rect.y) in self.REMOVED_ITEMS_HITBOXES:
                continue

            list_hitboxes.append(hitbox_rect)

        return list_hitboxes

    def create_animated_decor(self):
        items = []

        for decoration in self.TILEMAP.get_layer_by_name("декорація"):
            if decoration.id == UFO_OBJECT_ID:
                items.append(BurningUFO(decoration.x, decoration.y))

            elif decoration.id == DROP_OBJECT_ID:
                bbox = decoration.image.get_bounding_rect()
                drop_x = decoration.x + bbox.centerx
                drop_y = decoration.y + bbox.top

                #крапля падає на найближчий блок під нею
                ground_y = self.TILEMAP.height * self.TILEMAP.tileheight

                for block in self.TILEMAP.get_layer_by_name("колізія блоків"):
                    if block.width and block.x <= drop_x <= block.x + block.width and drop_y + bbox.height <= block.y < ground_y:
                        ground_y = block.y

                items.append(WaterDrop(drop_x, drop_y, ground_y))

        return items

    def blit_decorations(self, window):
        if self.ANIMATED_DECOR is None:
            self.ANIMATED_DECOR = self.create_animated_decor()

        for decoration in self.TILEMAP.get_layer_by_name("декорація"):
            if decoration.id in (UFO_OBJECT_ID, DROP_OBJECT_ID):
                continue

            window.blit(decoration.image, (decoration.x, decoration.y))

        for item in self.ANIMATED_DECOR:
            item.draw(window)

    def delete_tile(self, x: int, y: int, layer_name: str):

        layer = self.TILEMAP.get_layer_by_name(layer_name)

        column = int(x // self.TILEMAP.tilewidth)
        row = int(y // self.TILEMAP.tileheight)

        if 0 <= row < len(layer.data) and 0 <= column < len(layer.data[row]):
            layer.data[row][column] = 0

    def remove_item(self, item: str, hitbox: pygame.Rect):
        
        tile_layer_name, hitboxes_layer_name = ITEM_LAYERS[item]

        self.delete_tile(
            x = hitbox.centerx,
            y = hitbox.centery,
            layer_name = tile_layer_name
        )

        removed_hitbox = (hitboxes_layer_name, hitbox.x, hitbox.y)

        if removed_hitbox not in self.REMOVED_ITEMS_HITBOXES:
            self.REMOVED_ITEMS_HITBOXES.append(removed_hitbox)

    def get_item_property(self, item: str, hitbox: pygame.Rect, name: str):
        layer_name = ITEM_LAYERS[item][1]

        for obj in self.TILEMAP.get_layer_by_name(layer_name):
            if int(obj.x) == hitbox.x and int(obj.y) == hitbox.y:
                return obj.properties.get(name)

map_object = Map(tile_map = "Map.tmx")