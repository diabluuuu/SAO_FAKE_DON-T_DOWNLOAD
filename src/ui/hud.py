import os

import pygame

from src import settings

BAR_WIDTH = 64
BAR_HEIGHT = 6
BAR_LABEL_WIDTH = 16


def load_font(size):
    if os.path.exists(settings.FONT_PATH):
        return pygame.font.Font(settings.FONT_PATH, size)
    return pygame.font.Font(None, size)


def render_text(font, text, color):
    return font.render(text, False, color)


def blit_centered(surface, image, y):
    surface.blit(image, image.get_rect(midtop=(surface.get_width() // 2, y)))


class Hud:
    def __init__(self):
        self.font = load_font(14)

    def draw(self, surface, player):
        self.draw_bar(surface, (6, 7), "HP", player.hp, player.max_hp, settings.COLOR_HP)
        self.draw_bar(surface, (6, 19), "MP", player.mp, player.max_mp, settings.COLOR_MP)

    def draw_bar(self, surface, topleft, label, value, maximum, color):
        x, y = topleft
        text = render_text(self.font, label, settings.COLOR_TEXT)
        surface.blit(text, text.get_rect(midleft=(x, y + BAR_HEIGHT // 2)))
        back = pygame.Rect(x + BAR_LABEL_WIDTH, y, BAR_WIDTH, BAR_HEIGHT)
        ratio = max(0.0, min(1.0, value / maximum)) if maximum > 0 else 0.0
        fill = back.copy()
        fill.width = round(back.width * ratio)
        surface.fill(settings.COLOR_BAR_BACK, back)
        surface.fill(color, fill)
        pygame.draw.rect(surface, settings.COLOR_OUTLINE, back.inflate(2, 2), 1)


class MenuScreen:
    def __init__(self):
        self.title_font = load_font(34)
        self.text_font = load_font(16)
        self.timer = 0.0

    def update(self, dt):
        self.timer += dt

    def draw(self, surface):
        surface.fill(settings.COLOR_MENU_BG)
        title = render_text(self.title_font, settings.TITLE.upper(), settings.COLOR_TITLE)
        blit_centered(surface, title, 44)
        if int(self.timer * 2) % 2 == 0:
            prompt = render_text(self.text_font, "PRESS ENTER TO START", settings.COLOR_TEXT)
            blit_centered(surface, prompt, 104)
        hint = render_text(self.text_font, "WASD / ARROWS: MOVE    ESC: QUIT", settings.COLOR_TEXT_DIM)
        blit_centered(surface, hint, 150)


class PauseScreen:
    def __init__(self):
        self.title_font = load_font(28)
        self.text_font = load_font(16)
        self.overlay = pygame.Surface((settings.BASE_WIDTH, settings.BASE_HEIGHT), pygame.SRCALPHA)
        self.overlay.fill(settings.COLOR_PAUSE_OVERLAY)

    def draw(self, surface):
        surface.blit(self.overlay, (0, 0))
        title = render_text(self.title_font, "PAUSED", settings.COLOR_TITLE)
        blit_centered(surface, title, 62)
        resume = render_text(self.text_font, "ESC / P: RESUME", settings.COLOR_TEXT)
        blit_centered(surface, resume, 100)
        back = render_text(self.text_font, "BACKSPACE: MAIN MENU", settings.COLOR_TEXT_DIM)
        blit_centered(surface, back, 116)
