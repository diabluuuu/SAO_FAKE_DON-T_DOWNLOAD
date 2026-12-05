import copy

import pygame

from src import settings
from src.entities.animation import AnimationSpec
from src.entities.entity import Entity

DIRECTION_ROWS = ("down", "up", "left", "right")
DEFAULT_EQUIPPED_PET = "tiger_king"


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
        self.hp = self.max_hp
        self.max_mp = settings.PLAYER_MAX_MP
        self.mp = self.max_mp
        self.atk = settings.PLAYER_DEFAULT_ATK
        self.defense = settings.PLAYER_DEFAULT_DEFENSE
        self.level = settings.PLAYER_DEFAULT_LEVEL
        self.exp = settings.PLAYER_DEFAULT_EXP
        self.gold = settings.PLAYER_DEFAULT_GOLD
        self.inventory = []
        self.gems = 0
        self.unlocked_charms = []
        self.equipped_charms = []
        self.unlocked_pets = [DEFAULT_EQUIPPED_PET]
        self.equipped_pet = DEFAULT_EQUIPPED_PET
        self.load_animations(settings.PLAYER_SHEET_PATH, settings.PLAYER_FRAME_SIZE, ANIMATION_LAYOUT)

    @property
    def x(self):
        return self.pos.x

    @x.setter
    def x(self, value):
        self.pos.x = float(value)
        self.sync_hitbox()

    @property
    def y(self):
        return self.pos.y

    @y.setter
    def y(self, value):
        self.pos.y = float(value)
        self.sync_hitbox()

    @property
    def rect(self):
        return self.hitbox

    @rect.setter
    def rect(self, value):
        self.hitbox = value
        self.pos.update(float(value.x), float(value.y))

    def reset_run_stats(self):
        self.speed = settings.PLAYER_SPEED
        self.max_hp = settings.PLAYER_MAX_HP
        self.hp = self.max_hp
        self.max_mp = settings.PLAYER_MAX_MP
        self.mp = self.max_mp
        self.atk = settings.PLAYER_DEFAULT_ATK
        self.defense = settings.PLAYER_DEFAULT_DEFENSE
        self.level = settings.PLAYER_DEFAULT_LEVEL
        self.exp = settings.PLAYER_DEFAULT_EXP
        self.gold = settings.PLAYER_DEFAULT_GOLD
        self.inventory = []

    def apply_meta(self, meta):
        if not isinstance(meta, dict):
            meta = {}
        self.gems = int(meta.get("gems", 0))
        self.unlocked_charms = copy.deepcopy(list(meta.get("unlocked_charms", [])))
        equipped = list(meta.get("equipped_charms", []))[:settings.MAX_EQUIPPED_CHARMS]
        self.equipped_charms = copy.deepcopy(equipped)
        unlocked_pets = meta.get("unlocked_pets")
        if isinstance(unlocked_pets, list):
            self.unlocked_pets = copy.deepcopy(unlocked_pets)
        else:
            self.unlocked_pets = [DEFAULT_EQUIPPED_PET]
        self.equipped_pet = meta["equipped_pet"] if "equipped_pet" in meta else DEFAULT_EQUIPPED_PET

    def to_meta_dict(self):
        equipped = list(getattr(self, "equipped_charms", []))[:settings.MAX_EQUIPPED_CHARMS]
        unlocked_pets = getattr(self, "unlocked_pets", [DEFAULT_EQUIPPED_PET])
        equipped_pet = getattr(self, "equipped_pet", DEFAULT_EQUIPPED_PET)
        return {
            "gems": int(getattr(self, "gems", 0)),
            "unlocked_charms": copy.deepcopy(list(getattr(self, "unlocked_charms", []))),
            "equipped_charms": copy.deepcopy(equipped),
            "unlocked_pets": copy.deepcopy(list(unlocked_pets)),
            "equipped_pet": equipped_pet,
        }

    def to_run_dict(self, map_name):
        max_hp = getattr(self, "max_hp", settings.PLAYER_MAX_HP)
        max_mp = getattr(self, "max_mp", settings.PLAYER_MAX_MP)
        return {
            "map_name": map_name,
            "x": round(float(self.x), 2),
            "y": round(float(self.y), 2),
            "hp": getattr(self, "hp", max_hp),
            "max_hp": max_hp,
            "mp": getattr(self, "mp", max_mp),
            "max_mp": max_mp,
            "atk": getattr(self, "atk", settings.PLAYER_DEFAULT_ATK),
            "defense": getattr(self, "defense", settings.PLAYER_DEFAULT_DEFENSE),
            "level": getattr(self, "level", settings.PLAYER_DEFAULT_LEVEL),
            "exp": getattr(self, "exp", settings.PLAYER_DEFAULT_EXP),
            "gold": getattr(self, "gold", settings.PLAYER_DEFAULT_GOLD),
            "inventory": copy.deepcopy(list(getattr(self, "inventory", []))),
        }

    def apply_run_dict(self, run_data):
        if not isinstance(run_data, dict):
            return
        if "x" in run_data:
            self.x = float(run_data["x"])
        if "y" in run_data:
            self.y = float(run_data["y"])
        self.rect.topleft = (round(self.x), round(self.y))
        self.max_hp = run_data.get("max_hp", self.max_hp)
        self.hp = run_data.get("hp", self.max_hp)
        self.max_mp = run_data.get("max_mp", self.max_mp)
        self.mp = run_data.get("mp", self.max_mp)
        self.atk = run_data.get("atk", self.atk)
        self.defense = run_data.get("defense", self.defense)
        self.level = run_data.get("level", self.level)
        self.exp = run_data.get("exp", self.exp)
        self.gold = run_data.get("gold", self.gold)
        self.inventory = copy.deepcopy(list(run_data.get("inventory", [])))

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
