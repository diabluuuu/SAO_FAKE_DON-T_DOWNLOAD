import os

import pygame

from src import settings
from src.entities.animation import build_animator


class Entity:
    def __init__(self, x, y, width=settings.TILE_SIZE, height=settings.TILE_SIZE):
        self.pos = pygame.Vector2(x, y)
        self.velocity = pygame.Vector2(0, 0)
        self.direction = "down"
        self.hitbox = pygame.Rect(0, 0, width, height)
        self.animator = None
        self.color = settings.COLOR_ENTITY
        self.sync_hitbox()

    @property
    def center(self):
        return pygame.Vector2(self.pos.x + self.hitbox.width / 2,
                              self.pos.y + self.hitbox.height / 2)

    @property
    def is_moving(self):
        return self.velocity.length_squared() > 0

    @property
    def animation_name(self):
        action = "walk" if self.is_moving else "idle"
        return f"{action}_{self.direction}"

    def sync_hitbox(self):
        self.hitbox.topleft = (round(self.pos.x), round(self.pos.y))

    def load_animations(self, sheet_path, frame_size, layout):
        if not os.path.exists(sheet_path):
            return False
        self.animator = build_animator(sheet_path, frame_size, layout)
        return True

    def update(self, dt, tilemap):
        self.move(dt, tilemap)
        self.update_animation(dt)

    def move(self, dt, tilemap):
        self.pos.x += self.velocity.x * dt
        self.sync_hitbox()
        self.resolve_collisions(tilemap, "x")
        self.pos.y += self.velocity.y * dt
        self.sync_hitbox()
        self.resolve_collisions(tilemap, "y")

    def resolve_collisions(self, tilemap, axis):
        for tile in tilemap.solid_rects_near(self.hitbox):
            if not self.hitbox.colliderect(tile):
                continue
            if axis == "x":
                self.push_out_x(tile)
            else:
                self.push_out_y(tile)
            self.sync_hitbox()

    def push_out_x(self, tile):
        if self.velocity.x > 0:
            self.pos.x = tile.left - self.hitbox.width
        elif self.velocity.x < 0:
            self.pos.x = tile.right

    def push_out_y(self, tile):
        if self.velocity.y > 0:
            self.pos.y = tile.top - self.hitbox.height
        elif self.velocity.y < 0:
            self.pos.y = tile.bottom

    def update_animation(self, dt):
        if self.animator is None:
            return
        self.animator.play(self.animation_name)
        self.animator.update(dt)

    def current_frame(self):
        return self.animator.frame if self.animator else None

    def draw(self, surface, camera):
        screen_rect = camera.apply(self.hitbox)
        frame = self.current_frame()
        if frame is None:
            self.draw_placeholder(surface, screen_rect)
        else:
            surface.blit(frame, frame.get_rect(midbottom=screen_rect.midbottom))

    def draw_placeholder(self, surface, rect):
        pygame.draw.rect(surface, self.color, rect)
        pygame.draw.rect(surface, settings.COLOR_OUTLINE, rect, 1)
        surface.fill(settings.COLOR_FACING, self.facing_marker(rect))

    def facing_marker(self, rect):
        size = 4
        dx, dy = settings.DIRECTIONS[self.direction]
        reach_x = rect.width // 2 - size // 2 - 1
        reach_y = rect.height // 2 - size // 2 - 1
        marker = pygame.Rect(0, 0, size, size)
        marker.center = (rect.centerx + dx * reach_x, rect.centery + dy * reach_y)
        return marker
