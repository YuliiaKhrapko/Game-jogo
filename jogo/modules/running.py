import pygame

from .events import check_quit
from .window import window, WINDOW_WIDTH
from .menu import show_menu
from .background import game_background
from .tilemap import map_object
from .hero import hero
from .robot import robot
from .bots import bots, all_bots_powered
from .plant import plants
from .fonts import hud_font
from utils import create_path

pygame.init()

def reset_game():
    #повертаємо все в початковий стан перед новою грою
    map_object.reset()
    hero.reset()
    robot.reset()
    for plant in plants:
        plant.reset()

    for bot in bots:
        bot.reset()

def run():
    running = True
    clock = pygame.time.Clock()

    list_hitboxes = map_object.create_hitboxes(layer_name = "колізія блоків")
    list_ladders = map_object.create_ladders()

    heart_full_image = pygame.image.load(create_path("assets/images/shiled/heart/4.png"))

    shield_image = pygame.image.load(create_path("assets/images/shiled/0.png"))

    margin = 15
    gap = 6

    #скільки кадрів ще показувати підказку біля правого краю
    edge_hint_timer = 0

    #меню при запуску гри
    if not show_menu():
        pygame.quit()
        return

    while running:
        window.blit(game_background, (0, 0))

        open_menu = False

        for event in pygame.event.get():

            if check_quit(event):
                running = False

            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                open_menu = True

        #Esc головне меню без скидання прогресу (герой, предмети, боти лишаються як були)
        if open_menu and running:
            paused_at = pygame.time.get_ticks()

            if show_menu(paused = True):
                robot.shift_timers(pygame.time.get_ticks() - paused_at)
            else:
                running = False

            continue

        map_object.blit_map()
        #map_object.blit_hitboxes_map()
        map_object.blit_decorations(window)

        hero.gravity()
        hero.move()
        hero.climbing_ladder(list_ladders)

        hero.collision_top(list_hitboxes)
        hero.collision_bottom(list_hitboxes)
        hero.collision_right(list_hitboxes)
        hero.collision_left(list_hitboxes)

        hero.jump(list_hitboxes)

        hearts_hitboxes = map_object.create_hitboxes(layer_name = "колізія сердець")
        shields_hitboxes = map_object.create_hitboxes(layer_name = "колізія щит")
        batteries_hitboxes = map_object.create_hitboxes(layer_name = "колізія батарейок")
        keys_hitboxes = map_object.create_hitboxes(layer_name = "колізія ключів")

        hero.collision_items(hearts_hitboxes, item = "heart")
        hero.collision_items(shields_hitboxes, item = "shield")
        hero.collision_items(batteries_hitboxes, item = "battery")
        hero.collision_items(keys_hitboxes, item = "key")

        #передача батарейок статичним ботам (за кольором)
        for bot in bots:
            bot.try_receive(hero)

        #без батарейок у обох ботів вийти за правий край карти не можна
        all_powered = all_bots_powered()

        if not all_powered and hero.HITBOX.right > WINDOW_WIDTH:
            hero.HITBOX.right = WINDOW_WIDTH
            hero.X = hero.HITBOX.x
            edge_hint_timer = 120

        for bot in bots:
            bot.draw()

        for plant in plants:
            plant.update(hero)
            plant.draw()
            #plant.blit_hitbox()

        robot.move()
        robot.shoot()
        robot.collision_bullets(hero, list_hitboxes)
        robot.draw()
        #robot.blit_hitbox()

        hero.draw()
        #hero.blit_hitbox()

        for index in range(hero.HEARTS):
            if index < hero.HEARTS:
                heart_image = heart_full_image

            window.blit(heart_image, (
                margin + index * (heart_full_image.get_width() + gap),
                margin
            ))

        #картинка щита з'являється лише коли щит зібраний, без лічильника
        if hero.SHIELDS > 0:
            shield_y = margin + heart_full_image.get_height() + 10

            window.blit(shield_image, (margin, shield_y))

        if edge_hint_timer > 0:
            edge_hint_timer -= 1

            hint_text = hud_font.render(
                "Потрібно віддати батарейки роботам!",
                True,
                (255, 210, 80)
            )
            window.blit(hint_text, (
                (WINDOW_WIDTH - hint_text.get_width()) // 2,
                margin + 40
            ))

        clock.tick(60)
        pygame.display.flip()

        #у персонажа закінчилися серця
        #персонаж пересік праву сторону вікна
        game_over = hero.HEARTS <= 0
        crossed_right_side = all_powered and hero.HITBOX.right > WINDOW_WIDTH

        if game_over or crossed_right_side:
            if show_menu():
                reset_game()
            else:
                running = False

    pygame.quit()
