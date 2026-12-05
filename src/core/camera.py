import math

import pygame

from src import settings


class Camera:
    def __init__(self, view_width, view_height, world_width, world_height, smoothing=settings.CAMERA_SMOOTHING):
        self.view_width = view_width
        self.view_height = view_height
        self.world_width = world_width
        self.world_height = world_height
        self.smoothing = smoothing
        self.position = pygame.Vector2(0, 0)

    @property
    def offset(self):
        return round(self.position.x), round(self.position.y)

    def target_position(self, target_center):
        x = target_center[0] - self.view_width / 2
        y = target_center[1] - self.view_height / 2
        return pygame.Vector2(self.clamp_axis(x, self.view_width, self.world_width),
                              self.clamp_axis(y, self.view_height, self.world_height))

    @staticmethod
    def clamp_axis(value, view_size, world_size):
        if world_size <= view_size:
            return (world_size - view_size) / 2
        return max(0, min(value, world_size - view_size))

    def snap_to(self, target_center):
        self.position = self.target_position(target_center)

    def update(self, target_center, dt):
        target = self.target_position(target_center)
        factor = 1 - math.exp(-self.smoothing * dt)
        self.position += (target - self.position) * factor

    def apply(self, rect):
        ox, oy = self.offset
        return rect.move(-ox, -oy)

    def apply_point(self, point):
        ox, oy = self.offset
        return point[0] - ox, point[1] - oy
