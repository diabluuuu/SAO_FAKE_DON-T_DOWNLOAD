from enum import Enum, auto

import pygame

from src import settings
from src.core.camera import Camera
from src.entities.player import Player
from src.ui.hud import Hud, MenuScreen, PauseScreen
from src.world.tilemap import TileMap


class GameState(Enum):
    MENU = auto()
    PLAYING = auto()
    PAUSE = auto()


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(settings.TITLE)
        self.window = pygame.display.set_mode((settings.WINDOW_WIDTH, settings.WINDOW_HEIGHT))
        self.canvas = pygame.Surface((settings.BASE_WIDTH, settings.BASE_HEIGHT)).convert()
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = GameState.MENU
        self.tilemap = None
        self.camera = None
        self.player = None
        self.entities = []
        self.hud = Hud()
        self.menu = MenuScreen()
        self.pause_screen = PauseScreen()

    def run(self):
        while self.running:
            dt = min(self.clock.tick(settings.FPS) / 1000.0, settings.MAX_DT)
            self.handle_events()
            self.update(dt)
            self.draw()
            self.present()
        pygame.quit()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                self.on_key_down(event.key)

    def on_key_down(self, key):
        handlers = {
            GameState.MENU: self.on_menu_key,
            GameState.PLAYING: self.on_playing_key,
            GameState.PAUSE: self.on_pause_key,
        }
        handlers[self.state](key)

    def on_menu_key(self, key):
        if key in settings.KEYS_CONFIRM:
            self.start_game()
        elif key in settings.KEYS_QUIT:
            self.running = False

    def on_playing_key(self, key):
        if key in settings.KEYS_PAUSE:
            self.state = GameState.PAUSE

    def on_pause_key(self, key):
        if key in settings.KEYS_PAUSE:
            self.state = GameState.PLAYING
        elif key in settings.KEYS_BACK:
            self.state = GameState.MENU

    def start_game(self):
        self.tilemap = TileMap(settings.MAP_PATH)
        spawn_x, spawn_y = self.tilemap.spawn_pixels
        self.player = Player(spawn_x, spawn_y)
        self.entities = [self.player]
        self.camera = Camera(settings.BASE_WIDTH, settings.BASE_HEIGHT,
                             self.tilemap.pixel_width, self.tilemap.pixel_height)
        self.camera.snap_to(self.player.center)
        self.state = GameState.PLAYING

    def update(self, dt):
        if self.state == GameState.MENU:
            self.menu.update(dt)
        elif self.state == GameState.PLAYING:
            self.update_world(dt)

    def update_world(self, dt):
        for entity in self.entities:
            entity.update(dt, self.tilemap)
        self.camera.update(self.player.center, dt)

    def draw(self):
        if self.state == GameState.MENU:
            self.menu.draw(self.canvas)
            return
        self.draw_world()
        self.hud.draw(self.canvas, self.player)
        if self.state == GameState.PAUSE:
            self.pause_screen.draw(self.canvas)

    def draw_world(self):
        self.canvas.fill(settings.COLOR_VOID)
        self.tilemap.draw_ground(self.canvas, self.camera)
        self.tilemap.draw_collision(self.canvas, self.camera)
        for entity in sorted(self.entities, key=lambda item: item.hitbox.bottom):
            entity.draw(self.canvas, self.camera)

    def present(self):
        pygame.transform.scale(self.canvas, self.window.get_size(), self.window)
        pygame.display.flip()
