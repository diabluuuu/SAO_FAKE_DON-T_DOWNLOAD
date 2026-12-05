import os

import pygame

TITLE = "Pixel RPG"
FPS = 60
MAX_DT = 0.05

BASE_WIDTH = 320
BASE_HEIGHT = 180
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
WINDOW_WIDTH = SCREEN_WIDTH
WINDOW_HEIGHT = SCREEN_HEIGHT
FULLSCREEN_DEFAULT = True

TILE_SIZE = 16

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
MAP_PATH = os.path.join(DATA_DIR, "map_01.json")
SAVE_PATH = os.path.join(DATA_DIR, "save.json")
FONT_PATH = os.path.join(ASSETS_DIR, "fonts", "pixel.ttf")
PLAYER_SHEET_PATH = os.path.join(ASSETS_DIR, "sprites", "player.png")

PLAYER_SPEED = 72
PLAYER_FRAME_SIZE = (16, 16)
PLAYER_MAX_HP = 100
PLAYER_MAX_MP = 50
PLAYER_DEFAULT_ATK = 10
PLAYER_DEFAULT_DEFENSE = 5
PLAYER_DEFAULT_LEVEL = 1
PLAYER_DEFAULT_EXP = 0
PLAYER_DEFAULT_GOLD = 0
MAX_EQUIPPED_CHARMS = 3
NOTIFICATION_DURATION = 2.0

CAMERA_SMOOTHING = 10.0

PALETTE = {
    "black": (13, 13, 20),
    "white": (240, 240, 235),
    "grey": (120, 120, 130),
    "dark_grey": (44, 46, 58),
    "red": (204, 62, 62),
    "dark_red": (92, 26, 32),
    "blue": (72, 112, 224),
    "dark_blue": (24, 34, 82),
    "green": (84, 164, 72),
    "yellow": (244, 204, 84),
    "orange": (232, 140, 60),
}

COLOR_VOID = PALETTE["black"]
COLOR_MENU_BG = PALETTE["dark_blue"]
COLOR_TITLE = PALETTE["yellow"]
COLOR_TEXT = PALETTE["white"]
COLOR_TEXT_DIM = PALETTE["grey"]
COLOR_OUTLINE = PALETTE["black"]
COLOR_HP = PALETTE["red"]
COLOR_MP = PALETTE["blue"]
COLOR_BAR_BACK = PALETTE["dark_grey"]
COLOR_PLAYER = PALETTE["green"]
COLOR_ENTITY = PALETTE["orange"]
COLOR_FACING = PALETTE["white"]
COLOR_MISSING_TILE = (255, 0, 255)
COLOR_PAUSE_OVERLAY = (*PALETTE["black"], 150)

DIRECTIONS = {
    "up": (0, -1),
    "down": (0, 1),
    "left": (-1, 0),
    "right": (1, 0),
}

KEYS_UP = (pygame.K_w, pygame.K_UP)
KEYS_DOWN = (pygame.K_s, pygame.K_DOWN)
KEYS_LEFT = (pygame.K_a, pygame.K_LEFT)
KEYS_RIGHT = (pygame.K_d, pygame.K_RIGHT)
KEYS_CONFIRM = (pygame.K_RETURN, pygame.K_KP_ENTER)
KEYS_LOAD = (pygame.K_l,)
KEYS_PAUSE = (pygame.K_ESCAPE, pygame.K_p)
KEYS_SAVE = (pygame.K_F5,)
KEYS_BACK = (pygame.K_BACKSPACE,)
KEYS_MENU = (pygame.K_q, pygame.K_BACKSPACE)
KEYS_RESTART = (pygame.K_r,)
KEYS_QUIT = (pygame.K_ESCAPE,)
KEYS_FULLSCREEN = (pygame.K_F11,)
