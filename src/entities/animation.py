from dataclasses import dataclass

import pygame


@dataclass(frozen=True)
class AnimationSpec:
    row: int
    frames: int
    duration: float = 0.15
    start_col: int = 0
    loop: bool = True


class SpriteSheet:
    def __init__(self, path, frame_width, frame_height):
        self.image = pygame.image.load(path).convert_alpha()
        self.frame_width = frame_width
        self.frame_height = frame_height
        self.columns = self.image.get_width() // frame_width
        self.rows = self.image.get_height() // frame_height

    def get_frame(self, col, row):
        if not (0 <= col < self.columns and 0 <= row < self.rows):
            raise IndexError(f"Frame ({col}, {row}) is outside the sprite sheet")
        area = pygame.Rect(col * self.frame_width, row * self.frame_height,
                           self.frame_width, self.frame_height)
        return self.image.subsurface(area).copy()

    def get_frames(self, row, count, start_col=0):
        return [self.get_frame(start_col + index, row) for index in range(count)]


class Animation:
    def __init__(self, frames, duration=0.15, loop=True):
        self.frames = frames
        self.duration = duration
        self.loop = loop
        self.elapsed = 0.0
        self.index = 0
        self.finished = False

    @property
    def frame(self):
        return self.frames[self.index]

    def reset(self):
        self.elapsed = 0.0
        self.index = 0
        self.finished = False

    def update(self, dt):
        if self.finished or len(self.frames) < 2:
            return
        self.elapsed += dt
        while self.elapsed >= self.duration:
            self.elapsed -= self.duration
            self.advance()

    def advance(self):
        if self.index + 1 < len(self.frames):
            self.index += 1
        elif self.loop:
            self.index = 0
        else:
            self.finished = True


class Animator:
    def __init__(self):
        self.animations = {}
        self.current_name = None

    def add(self, name, animation):
        self.animations[name] = animation

    def has(self, name):
        return name in self.animations

    def play(self, name):
        if name == self.current_name or name not in self.animations:
            return
        self.current_name = name
        self.animations[name].reset()

    @property
    def current(self):
        return self.animations.get(self.current_name)

    @property
    def frame(self):
        current = self.current
        return current.frame if current else None

    def update(self, dt):
        current = self.current
        if current:
            current.update(dt)


def build_animator(sheet_path, frame_size, layout):
    sheet = SpriteSheet(sheet_path, frame_size[0], frame_size[1])
    animator = Animator()
    for name, spec in layout.items():
        frames = sheet.get_frames(spec.row, spec.frames, spec.start_col)
        animator.add(name, Animation(frames, spec.duration, spec.loop))
    return animator
