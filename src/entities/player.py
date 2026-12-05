import pygame

from src import settings
from src.entities.animation import AnimationSpec
from src.entities.entity import Entity

DIRECTION_ROWS = ("down", "up", "left", "right")


def build_layout():
    layout = {}
    for index, direction in enumerate(DIRECTION_ROWS):
        layout[f"idle_{direction}"] = AnimationSpec(row=index, frames=2, duration=0.4)
        layout[f"walk_{direction}"] = AnimationSpec(row=index + len(DIRECTION_ROWS), frames=4, duration=0.12)
    return layout


ANIMATION_LAYOUT = build_layout()


def is_pressed(keys, bindings):
    return any(keys[key] for key in bindings)


class Player(Entity):
    def __init__(self, x, y):
        super().__init__(x, y)
        self.color = settings.COLOR_PLAYER
        self.speed = settings.PLAYER_SPEED
        self.max_hp = settings.PLAYER_MAX_HP
        self.hp = 75
        self.max_mp = settings.PLAYER_MAX_MP
        self.mp = 30
        self.load_animations(settings.PLAYER_SHEET_PATH, settings.PLAYER_FRAME_SIZE, ANIMATION_LAYOUT)

    @staticmethod
    def read_direction(keys):
        x = int(is_pressed(keys, settings.KEYS_RIGHT)) - int(is_pressed(keys, settings.KEYS_LEFT))
        y = int(is_pressed(keys, settings.KEYS_DOWN)) - int(is_pressed(keys, settings.KEYS_UP))
        direction = pygame.Vector2(x, y)
        if direction.length_squared() > 0:
            direction = direction.normalize()
        return direction

    def update_facing(self, move):
        if move.x == 0 and move.y == 0:
            return
        horizontal = "right" if move.x > 0 else "left"
        vertical = "down" if move.y > 0 else "up"
        if move.y == 0:
            self.direction = horizontal
        elif move.x == 0:
            self.direction = vertical
        elif self.direction not in (horizontal, vertical):
            self.direction = horizontal

    def update(self, dt, tilemap):
        move = self.read_direction(pygame.key.get_pressed())
        self.velocity = move * self.speed
        self.update_facing(move)
        super().update(dt, tilemap)
