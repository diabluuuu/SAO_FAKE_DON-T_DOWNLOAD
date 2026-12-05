import json

import pygame

from src import settings


def shade(color, amount):
    return tuple(max(0, min(255, channel + amount)) for channel in color[:3])


class TileMap:
    def __init__(self, path):
        data = self.read(path)
        self.tile_size = data.get("tile_size", settings.TILE_SIZE)
        self.cols = data["width"]
        self.rows = data["height"]
        self.spawn = tuple(data.get("spawn", (1, 1)))
        self.legend = data.get("legend", {})
        self.ground = data["ground"]
        self.collision = data["collision"]
        self.validate()
        self.pixel_width = self.cols * self.tile_size
        self.pixel_height = self.rows * self.tile_size
        self.ground_surface = self.bake("ground", opaque=True)
        self.collision_surface = self.bake("collision", opaque=False)

    @staticmethod
    def read(path):
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)

    def validate(self):
        for name, layer in (("ground", self.ground), ("collision", self.collision)):
            if len(layer) != self.rows or any(len(line) != self.cols for line in layer):
                raise ValueError(f"Layer '{name}' must be {self.cols}x{self.rows}")

    @property
    def spawn_pixels(self):
        return self.spawn[0] * self.tile_size, self.spawn[1] * self.tile_size

    def in_bounds(self, col, row):
        return 0 <= col < self.cols and 0 <= row < self.rows

    def is_solid(self, col, row):
        if not self.in_bounds(col, row):
            return True
        return self.collision[row][col] != 0

    def solid_rects_near(self, rect):
        size = self.tile_size
        first_col = rect.left // size
        last_col = (rect.right - 1) // size
        first_row = rect.top // size
        last_row = (rect.bottom - 1) // size
        for row in range(first_row, last_row + 1):
            for col in range(first_col, last_col + 1):
                if self.is_solid(col, row):
                    yield pygame.Rect(col * size, row * size, size, size)

    def tile_color(self, layer_name, tile_id):
        entry = self.legend.get(layer_name, {}).get(str(tile_id))
        if entry is None:
            return settings.COLOR_MISSING_TILE
        return tuple(entry["color"])

    def bake(self, layer_name, opaque):
        layer = getattr(self, layer_name)
        flags = 0 if opaque else pygame.SRCALPHA
        surface = pygame.Surface((self.pixel_width, self.pixel_height), flags)
        if opaque:
            surface.fill(settings.COLOR_VOID)
        for row, line in enumerate(layer):
            for col, tile_id in enumerate(line):
                if tile_id != 0:
                    self.bake_tile(surface, layer_name, tile_id, col, row)
        return surface.convert() if opaque else surface.convert_alpha()

    def bake_tile(self, surface, layer_name, tile_id, col, row):
        size = self.tile_size
        rect = pygame.Rect(col * size, row * size, size, size)
        color = self.tile_color(layer_name, tile_id)
        if layer_name == "ground":
            surface.fill(shade(color, 6 if (col + row) % 2 else 0), rect)
        else:
            surface.fill(color, rect)
            pygame.draw.rect(surface, shade(color, -28), rect, 1)

    def draw_ground(self, surface, camera):
        surface.blit(self.ground_surface, (-camera.offset[0], -camera.offset[1]))

    def draw_collision(self, surface, camera):
        surface.blit(self.collision_surface, (-camera.offset[0], -camera.offset[1]))
