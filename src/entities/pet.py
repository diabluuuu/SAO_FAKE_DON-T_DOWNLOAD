import base64
import io
import json
import math
import os
import re

import pygame

from src import settings

PETS_DATA_PATH = os.path.join(settings.DATA_DIR, "pets.json")
FOLLOW_DISTANCE = 28.0
MIN_PLAYER_DISTANCE = 24.0
MAX_LEASH_DISTANCE = 160.0
FOLLOW_SMOOTHING = 8.0
ATTACK_RANGE = 150.0
PROJECTILE_SPEED = 220.0
PROJECTILE_HIT_RADIUS = 10.0
PROJECTILE_LIFETIME = 1.5
FALLBACK_OUTER_COLOR = (232, 140, 60)
FALLBACK_INNER_COLOR = (244, 204, 84)
WIND_OUTER_COLOR = (72, 180, 232)
WIND_INNER_COLOR = (220, 245, 255)


def decode_piskel_to_png(piskel_path, output_path, target_size=(32, 32)):
    if not os.path.exists(piskel_path):
        return False
    try:
        with open(piskel_path, "r", encoding="utf-8") as file:
            raw = file.read()
        matches = re.findall(r"data:image/png;base64,([A-Za-z0-9+/=]+)", raw)
        if not matches:
            return False
        png_bytes = base64.b64decode(matches[0])
        image = pygame.image.load(io.BytesIO(png_bytes))
        if target_size and image.get_size() != tuple(target_size):
            image = pygame.transform.scale(image, target_size)
        out_dir = os.path.dirname(output_path)
        if out_dir:
            os.makedirs(out_dir, exist_ok=True)
        pygame.image.save(image, output_path)
        return True
    except (OSError, ValueError, pygame.error):
        return False


def load_pets_catalog(path=None):
    data_path = path or PETS_DATA_PATH
    if not os.path.exists(data_path):
        return {}
    try:
        with open(data_path, "r", encoding="utf-8") as file:
            raw = json.load(file)
    except (OSError, ValueError, TypeError):
        return {}
    catalog = {}
    if isinstance(raw, list):
        for entry in raw:
            if isinstance(entry, dict) and entry.get("id"):
                catalog[entry["id"]] = entry
    elif isinstance(raw, dict):
        items = raw.get("pets") if isinstance(raw.get("pets"), list) else None
        if items is not None:
            for entry in items:
                if isinstance(entry, dict) and entry.get("id"):
                    catalog[entry["id"]] = entry
        else:
            for key, entry in raw.items():
                if isinstance(entry, dict):
                    item = dict(entry)
                    item.setdefault("id", key)
                    catalog[item["id"]] = item
    return catalog


def get_entity_center(entity):
    if entity is None:
        return None
    center = getattr(entity, "center", None)
    if center is not None:
        return pygame.Vector2(center[0], center[1])
    rect = getattr(entity, "hitbox", None) or getattr(entity, "rect", None)
    if rect is not None:
        return pygame.Vector2(rect.centerx, rect.centery)
    pos = getattr(entity, "pos", None)
    if pos is not None:
        return pygame.Vector2(pos[0], pos[1])
    if hasattr(entity, "x") and hasattr(entity, "y"):
        return pygame.Vector2(float(entity.x), float(entity.y))
    return None


def is_alive_enemy(entity):
    if entity is None:
        return False
    if not getattr(entity, "alive", True):
        return False
    if getattr(entity, "is_dead", False):
        return False
    hp = getattr(entity, "hp", None)
    if hp is not None and hp <= 0:
        return False
    return get_entity_center(entity) is not None


def apply_damage_to_target(target, damage):
    take_damage = getattr(target, "take_damage", None)
    if callable(take_damage):
        take_damage(damage)
        return
    if hasattr(target, "hp"):
        target.hp = max(0, target.hp - damage)
        if target.hp <= 0 and hasattr(target, "alive"):
            target.alive = False


class PetProjectile:
    def __init__(self, start_pos, target, damage, skill_type="fireball"):
        self.pos = pygame.Vector2(start_pos[0], start_pos[1])
        self.target = target
        self.damage = int(max(1, damage))
        self.skill_type = skill_type
        self.speed = PROJECTILE_SPEED
        self.lifetime = PROJECTILE_LIFETIME
        self.alive = True
        target_center = get_entity_center(target)
        delta = (target_center - self.pos) if target_center is not None else pygame.Vector2(1, 0)
        self.direction = delta.normalize() if delta.length_squared() > 0 else pygame.Vector2(1, 0)

    def update(self, dt, enemies=None):
        if not self.alive:
            return
        self.lifetime -= dt
        if self.lifetime <= 0.0:
            self.alive = False
            return
        if is_alive_enemy(self.target):
            target_center = get_entity_center(self.target)
            delta = target_center - self.pos
            if delta.length() <= PROJECTILE_HIT_RADIUS:
                apply_damage_to_target(self.target, self.damage)
                self.alive = False
                return
            if delta.length_squared() > 0:
                self.direction = delta.normalize()
        self.pos += self.direction * self.speed * dt
        if is_alive_enemy(self.target):
            target_center = get_entity_center(self.target)
            if self.pos.distance_to(target_center) <= PROJECTILE_HIT_RADIUS:
                apply_damage_to_target(self.target, self.damage)
                self.alive = False
                return
        for candidate in enemies or ():
            if not is_alive_enemy(candidate):
                continue
            cand_center = get_entity_center(candidate)
            if self.pos.distance_to(cand_center) <= PROJECTILE_HIT_RADIUS:
                apply_damage_to_target(candidate, self.damage)
                self.alive = False
                return

    def draw(self, surface, camera=None):
        if not self.alive:
            return
        point = (round(self.pos.x), round(self.pos.y))
        if camera is not None:
            point = camera.apply_point(point)
        outer = WIND_OUTER_COLOR if self.skill_type == "wind_bolt" else FALLBACK_OUTER_COLOR
        inner = WIND_INNER_COLOR if self.skill_type == "wind_bolt" else FALLBACK_INNER_COLOR
        tail = (round(point[0] - self.direction.x * 4), round(point[1] - self.direction.y * 4))
        pygame.draw.circle(surface, outer, tail, 2)
        pygame.draw.circle(surface, outer, point, 4)
        pygame.draw.circle(surface, inner, point, 2)


class Pet:
    def __init__(self, x, y, pet_data=None, pet_id="tiger_king"):
        if pet_data is None:
            catalog = load_pets_catalog()
            pet_data = catalog.get(pet_id, {})
        self.id = pet_data.get("id", pet_id)
        self.name = pet_data.get("name", "Tieu Ho Vuong")
        self.rarity = pet_data.get("rarity", "SSR")
        self.sprite_path = pet_data.get("sprite", "assets/sprites/pets/tiger_king.png")
        self.atk_bonus = int(pet_data.get("atk_bonus", 5))
        self.speed_bonus = float(pet_data.get("speed_bonus", 0))
        self.skill_type = pet_data.get("skill_type", "fireball")
        self.skill_power = int(pet_data.get("skill_power", max(5, self.atk_bonus * 3)))
        self.cooldown = float(pet_data.get("cooldown", 2.5))
        self.cooldown_timer = 0.0
        self.hitbox = pygame.Rect(0, 0, settings.TILE_SIZE, settings.TILE_SIZE)
        self.pos = pygame.Vector2(float(x), float(y))
        self.sync_hitbox()
        self.facing_left = False
        self.bob_timer = 0.0
        self.is_moving = False
        self.projectiles = []
        self.base_image = self.load_sprite(self.sprite_path)
        self.flipped_image = pygame.transform.flip(self.base_image, True, False) if self.base_image else None

    @property
    def center(self):
        return pygame.Vector2(self.pos.x + self.hitbox.width / 2,
                              self.pos.y + self.hitbox.height / 2)

    @center.setter
    def center(self, value):
        self.pos.x = float(value[0]) - self.hitbox.width / 2
        self.pos.y = float(value[1]) - self.hitbox.height / 2
        self.sync_hitbox()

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

    def sync_hitbox(self):
        self.hitbox.topleft = (round(self.pos.x), round(self.pos.y))

    @staticmethod
    def resolve_sprite_path(sprite_path):
        if not sprite_path:
            return None
        if os.path.exists(sprite_path):
            return sprite_path
        candidate = os.path.join(settings.BASE_DIR, sprite_path)
        if os.path.exists(candidate):
            return candidate
        return sprite_path

    @classmethod
    def load_sprite(cls, sprite_path):
        resolved = cls.resolve_sprite_path(sprite_path)
        if not resolved:
            return None
        if resolved.endswith(".piskel") and os.path.exists(resolved):
            png_out = os.path.splitext(resolved)[0] + ".png"
            decode_piskel_to_png(resolved, png_out)
            resolved = png_out
        if not os.path.exists(resolved):
            return None
        try:
            loaded = pygame.image.load(resolved)
            if pygame.display.get_surface() is not None:
                return loaded.convert_alpha()
            return loaded
        except (OSError, pygame.error):
            return None

    def apply_passive_bonus(self, player):
        if player is None:
            return
        player.atk = int(getattr(player, "atk", settings.PLAYER_DEFAULT_ATK)) + self.atk_bonus
        if self.speed_bonus:
            player.speed = settings.PLAYER_SPEED + self.speed_bonus

    def apply_runtime_aura(self, player):
        if player is None:
            return
        if self.speed_bonus:
            player.speed = settings.PLAYER_SPEED + self.speed_bonus

    def place_behind_player(self, player):
        if player is None:
            return
        direction_vec = pygame.Vector2(settings.DIRECTIONS.get(getattr(player, "direction", "down"), (0, 1)))
        if direction_vec.length_squared() == 0:
            direction_vec = pygame.Vector2(0, 1)
        self.center = player.center - direction_vec * FOLLOW_DISTANCE
        self.projectiles.clear()

    def update_follow(self, dt, player):
        if player is None:
            return
        direction_vec = pygame.Vector2(settings.DIRECTIONS.get(getattr(player, "direction", "down"), (0, 1)))
        if direction_vec.length_squared() == 0:
            direction_vec = pygame.Vector2(0, 1)
        target_center = player.center - direction_vec * FOLLOW_DISTANCE
        current_center = self.center
        dist_to_player = current_center.distance_to(player.center)
        if dist_to_player > MAX_LEASH_DISTANCE:
            current_center = target_center
            self.is_moving = False
        else:
            delta_target = target_center - current_center
            if delta_target.length() > 1.0:
                factor = 1.0 - math.exp(-FOLLOW_SMOOTHING * dt)
                move_step = delta_target * factor
                if abs(move_step.x) > 0.05:
                    self.facing_left = move_step.x < 0
                current_center += move_step
                self.is_moving = delta_target.length() > 2.0
            else:
                self.is_moving = False
        away = current_center - player.center
        dist_after = away.length()
        if dist_after < MIN_PLAYER_DISTANCE:
            if dist_after > 1e-4:
                current_center = player.center + away.normalize() * MIN_PLAYER_DISTANCE
            else:
                current_center = player.center - direction_vec * MIN_PLAYER_DISTANCE
        self.center = current_center
        if self.is_moving:
            self.bob_timer += dt * 10.0
        else:
            self.bob_timer = 0.0

    def find_nearest_enemy(self, enemies):
        nearest = None
        best_dist = ATTACK_RANGE
        origin = self.center
        for enemy in enemies or ():
            if not is_alive_enemy(enemy):
                continue
            enemy_center = get_entity_center(enemy)
            dist = origin.distance_to(enemy_center)
            if dist <= best_dist:
                best_dist = dist
                nearest = enemy
        return nearest

    def trigger_skill(self, player, enemies):
        if self.skill_type == "heal" and player is not None:
            if getattr(player, "hp", 0) < getattr(player, "max_hp", 0):
                player.hp = min(player.max_hp, player.hp + self.skill_power)
                return True
        target = self.find_nearest_enemy(enemies)
        if target is None:
            return False
        target_center = get_entity_center(target)
        if target_center is not None and abs(target_center.x - self.center.x) > 1.0:
            self.facing_left = target_center.x < self.center.x
        bolt = PetProjectile(self.center, target, self.skill_power, self.skill_type)
        self.projectiles.append(bolt)
        return True

    def update(self, dt, player=None, enemies=None, tilemap=None):
        self.update_follow(dt, player)
        if self.cooldown_timer > 0.0:
            self.cooldown_timer = max(0.0, self.cooldown_timer - dt)
        if self.cooldown_timer <= 0.0:
            if self.trigger_skill(player, enemies):
                self.cooldown_timer = self.cooldown
        for projectile in self.projectiles:
            projectile.update(dt, enemies)
        self.projectiles = [proj for proj in self.projectiles if proj.alive]

    def draw_projectiles(self, surface, camera=None):
        for projectile in self.projectiles:
            projectile.draw(surface, camera)

    def draw(self, surface, camera=None, include_projectiles=True):
        screen_rect = camera.apply(self.hitbox) if camera is not None else self.hitbox.copy()
        bob_offset = round(math.sin(self.bob_timer) * 1.0) if self.is_moving else 0
        if self.base_image is not None:
            sprite = self.flipped_image if self.facing_left else self.base_image
            draw_rect = sprite.get_rect(midbottom=(screen_rect.centerx, screen_rect.bottom + bob_offset))
            surface.blit(sprite, draw_rect)
        else:
            center_pt = (screen_rect.centerx, screen_rect.centery - 2 + bob_offset)
            pygame.draw.circle(surface, settings.COLOR_OUTLINE, center_pt, 8)
            pygame.draw.circle(surface, FALLBACK_OUTER_COLOR, center_pt, 7)
            pygame.draw.circle(surface, FALLBACK_INNER_COLOR, (center_pt[0] - 2, center_pt[1] - 2), 3)
        if include_projectiles:
            self.draw_projectiles(surface, camera)


def create_pet(pet_id, player=None):
    if not pet_id:
        return None
    catalog = load_pets_catalog()
    pet_data = catalog.get(pet_id)
    if pet_data is None:
        pet_data = {"id": pet_id}
    start_x = player.x if player is not None else 0.0
    start_y = player.y if player is not None else 0.0
    pet = Pet(start_x, start_y, pet_data=pet_data, pet_id=pet_id)
    if player is not None:
        pet.place_behind_player(player)
    return pet
