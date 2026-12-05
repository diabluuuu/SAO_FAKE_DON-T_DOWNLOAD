import copy
import json
import os
from enum import Enum

import pygame

from src import settings
from src.core.camera import Camera
from src.entities.pet import create_pet
from src.entities.player import Player
from src.ui import hud as hud_ui
from src.world.tilemap import TileMap

SAVE_MESSAGE = "DA LUU GAME!"
LOAD_MESSAGE = "DA TAI GAME!"
NO_SAVE_MESSAGE = "CHUA CO FILE LUU!"
DEATH_MESSAGE = "BAN DA HY SINH - MAT TOAN BO TRANG BI & LEVEL!"
DEFAULT_PET_ID = "tiger_king"


class GameState(str, Enum):
    MENU = "MENU"
    PLAYING = "PLAYING"
    PAUSE = "PAUSE"
    GAMEOVER = "GAMEOVER"


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(settings.TITLE)
        self.fullscreen = settings.FULLSCREEN_DEFAULT
        self.window = self.apply_display_mode()
        self.canvas = pygame.Surface((settings.BASE_WIDTH, settings.BASE_HEIGHT)).convert()
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = GameState.MENU
        self.current_map_path = settings.MAP_PATH
        self.tilemap = None
        self.camera = None
        self.player = None
        self.pet = None
        self.enemies = []
        self.entities = []
        self.meta = self.default_meta()
        self.disk_meta_snapshot = None
        self.save_signature = None
        self.saved_run_available = False
        self.notification_text = ""
        self.notification_timer = 0.0
        self.hud = hud_ui.Hud()
        self.menu = hud_ui.MenuScreen()
        self.pause_screen = hud_ui.PauseScreen()
        gameover_cls = getattr(hud_ui, "GameOverScreen", None)
        self.gameover_screen = gameover_cls() if gameover_cls else None
        self.gameover_title_font = hud_ui.load_font(28)
        self.gameover_text_font = hud_ui.load_font(16)
        self.notice_font = hud_ui.load_font(14)
        os.makedirs("data", exist_ok=True)
        os.makedirs(settings.DATA_DIR, exist_ok=True)
        self.refresh_save_status()

    @staticmethod
    def default_meta():
        return {
            "gems": 0,
            "unlocked_charms": [],
            "equipped_charms": [],
            "unlocked_pets": [DEFAULT_PET_ID],
            "equipped_pet": DEFAULT_PET_ID,
        }

    @classmethod
    def normalize_meta(cls, meta):
        if not isinstance(meta, dict):
            return cls.default_meta()
        equipped = list(meta.get("equipped_charms", []))[:settings.MAX_EQUIPPED_CHARMS]
        unlocked_pets = meta.get("unlocked_pets")
        if not isinstance(unlocked_pets, list):
            unlocked_pets = [DEFAULT_PET_ID]
        equipped_pet = meta["equipped_pet"] if "equipped_pet" in meta else DEFAULT_PET_ID
        return {
            "gems": int(meta.get("gems", 0)),
            "unlocked_charms": copy.deepcopy(list(meta.get("unlocked_charms", []))),
            "equipped_charms": copy.deepcopy(equipped),
            "unlocked_pets": copy.deepcopy(unlocked_pets),
            "equipped_pet": equipped_pet,
        }

    def run(self):
        while self.running:
            dt = min(self.clock.tick(settings.FPS) / 1000.0, settings.MAX_DT)
            self.handle_events()
            self.update(dt)
            self.draw()
            self.present()
        pygame.quit()

    def apply_display_mode(self):
        flags = pygame.FULLSCREEN | pygame.SCALED if self.fullscreen else 0
        self.window = pygame.display.set_mode((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT), flags)
        return self.window

    def toggle_fullscreen(self):
        self.fullscreen = not self.fullscreen
        self.apply_display_mode()

    def show_notification(self, text, duration=settings.NOTIFICATION_DURATION):
        self.notification_text = text
        self.notification_timer = float(duration)
        print(text)

    @staticmethod
    def is_fullscreen_shortcut(key, mod):
        if key in settings.KEYS_FULLSCREEN:
            return True
        return bool(mod & pygame.KMOD_ALT) and key in settings.KEYS_CONFIRM

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                key = event.key
                mod = getattr(event, "mod", 0)
                scancode = getattr(event, "scancode", 0)
                if self.is_fullscreen_shortcut(key, mod):
                    self.toggle_fullscreen()
                    continue
                if key == pygame.K_F5 or scancode == pygame.KSCAN_F5:
                    if self.state in (GameState.PLAYING, GameState.PAUSE):
                        self.save_game()
                    continue
                if key == pygame.K_l or scancode == pygame.KSCAN_L:
                    if self.state in (GameState.MENU, GameState.PAUSE, GameState.PLAYING):
                        self.load_game()
                    continue
                self.dispatch_state_key(key, scancode)

    def on_key_down(self, key, mod=0, scancode=0):
        if self.is_fullscreen_shortcut(key, mod):
            self.toggle_fullscreen()
            return
        if key == pygame.K_F5 or scancode == pygame.KSCAN_F5:
            if self.state in (GameState.PLAYING, GameState.PAUSE):
                self.save_game()
            return
        if key == pygame.K_l or scancode == pygame.KSCAN_L:
            if self.state in (GameState.MENU, GameState.PAUSE, GameState.PLAYING):
                self.load_game()
            return
        self.dispatch_state_key(key, scancode)

    def dispatch_state_key(self, key, scancode=0):
        if self.state == GameState.MENU:
            self.on_menu_key(key, scancode)
        elif self.state == GameState.PLAYING:
            self.on_playing_key(key, scancode)
        elif self.state == GameState.PAUSE:
            self.on_pause_key(key, scancode)
        elif self.state == GameState.GAMEOVER:
            self.on_gameover_key(key, scancode)

    def on_menu_key(self, key, scancode=0):
        if key in settings.KEYS_CONFIRM:
            self.start_game()
        elif key == pygame.K_c or scancode == pygame.KSCAN_C:
            self.load_game()
        elif key in settings.KEYS_QUIT:
            self.running = False

    def on_playing_key(self, key, scancode=0):
        if key in settings.KEYS_PAUSE or scancode == pygame.KSCAN_P:
            if self.player:
                self.player.velocity = pygame.Vector2(0, 0)
            self.state = GameState.PAUSE

    def on_pause_key(self, key, scancode=0):
        if key in settings.KEYS_PAUSE or scancode == pygame.KSCAN_P:
            self.state = GameState.PLAYING
        elif key in settings.KEYS_MENU or scancode == pygame.KSCAN_Q:
            self.state = GameState.MENU

    def on_gameover_key(self, key, scancode=0):
        if key in settings.KEYS_RESTART or scancode == pygame.KSCAN_R:
            self.start_game()
        elif key in settings.KEYS_MENU or scancode == pygame.KSCAN_Q:
            self.notification_text = ""
            self.notification_timer = 0.0
            self.state = GameState.MENU

    def setup_world(self, map_path, spawn_pos=None):
        self.current_map_path = map_path
        self.tilemap = TileMap(map_path)
        spawn_x, spawn_y = spawn_pos if spawn_pos is not None else self.tilemap.spawn_pixels
        self.player = Player(spawn_x, spawn_y)
        self.enemies = []
        self.entities = [self.player]
        self.camera = Camera(settings.BASE_WIDTH, settings.BASE_HEIGHT,
                             self.tilemap.pixel_width, self.tilemap.pixel_height)
        self.camera.snap_to(self.player.center)

    def setup_pet(self, apply_bonus=False):
        self.pet = None
        if self.player is None:
            return
        pet_id = getattr(self.player, "equipped_pet", None)
        if not pet_id:
            return
        self.pet = create_pet(pet_id, self.player)
        if self.pet is not None:
            if apply_bonus:
                self.pet.apply_passive_bonus(self.player)
            else:
                self.pet.apply_runtime_aura(self.player)

    def collect_enemies(self):
        targets = []
        seen = set()
        for enemy in self.enemies:
            if enemy is not None and id(enemy) not in seen:
                seen.add(id(enemy))
                targets.append(enemy)
        for entity in self.entities:
            if entity is self.player or entity is self.pet or entity is None:
                continue
            if id(entity) not in seen and hasattr(entity, "hp"):
                seen.add(id(entity))
                targets.append(entity)
        return targets

    @staticmethod
    def file_signature(path):
        if not os.path.exists(path):
            return None
        stat = os.stat(path)
        return (stat.st_mtime_ns, stat.st_size)

    def read_save_file(self, path=None):
        save_path = path or settings.SAVE_PATH
        if not os.path.exists(save_path):
            return None
        try:
            with open(save_path, "r", encoding="utf-8") as file:
                data = json.load(file)
        except (OSError, ValueError, TypeError):
            return None
        return data if isinstance(data, dict) else None

    def write_save_file(self, meta_data, run_data, path=None):
        os.makedirs("data", exist_ok=True)
        save_path = path or settings.SAVE_PATH
        save_dir = os.path.dirname(save_path)
        if save_dir:
            os.makedirs(save_dir, exist_ok=True)
        normalized_meta = self.normalize_meta(meta_data)
        payload = {
            "meta": normalized_meta,
            "run": run_data,
        }
        with open(save_path, "w", encoding="utf-8") as file:
            json.dump(payload, file, indent=2, ensure_ascii=False)
        if save_path == settings.SAVE_PATH:
            self.meta = copy.deepcopy(normalized_meta)
            self.disk_meta_snapshot = copy.deepcopy(normalized_meta)
            self.saved_run_available = isinstance(run_data, dict)
            self.save_signature = self.file_signature(save_path)

    def refresh_save_status(self, path=None):
        save_path = path or settings.SAVE_PATH
        data = self.read_save_file(save_path)
        if data is None:
            if save_path == settings.SAVE_PATH:
                self.saved_run_available = False
                self.save_signature = None
            return
        disk_meta = self.normalize_meta(data.get("meta"))
        if save_path == settings.SAVE_PATH:
            if self.disk_meta_snapshot is None or disk_meta != self.disk_meta_snapshot:
                self.meta = copy.deepcopy(disk_meta)
                self.disk_meta_snapshot = copy.deepcopy(disk_meta)
            self.saved_run_available = isinstance(data.get("run"), dict)
            self.save_signature = self.file_signature(save_path)
        else:
            self.meta = copy.deepcopy(disk_meta)

    def has_saved_run(self, path=None):
        save_path = path or settings.SAVE_PATH
        if save_path == settings.SAVE_PATH:
            current_sig = self.file_signature(save_path)
            if current_sig != self.save_signature:
                self.refresh_save_status(save_path)
            return self.saved_run_available
        data = self.read_save_file(save_path)
        return isinstance(data, dict) and isinstance(data.get("run"), dict)

    def start_game(self):
        if self.player is not None:
            self.meta = self.player.to_meta_dict()
        else:
            self.refresh_save_status()
        self.setup_world(settings.MAP_PATH)
        self.player.reset_run_stats()
        self.player.apply_meta(self.meta)
        self.setup_pet(apply_bonus=True)
        self.notification_text = ""
        self.notification_timer = 0.0
        self.state = GameState.PLAYING

    @staticmethod
    def resolve_map_path(map_value):
        if not map_value or not isinstance(map_value, str):
            return settings.MAP_PATH
        if os.path.isabs(map_value) and os.path.exists(map_value):
            return map_value
        if os.path.exists(map_value):
            return os.path.abspath(map_value)
        filename = map_value if map_value.endswith(".json") else f"{map_value}.json"
        candidate = os.path.join(settings.DATA_DIR, os.path.basename(filename))
        if os.path.exists(candidate):
            return candidate
        return settings.MAP_PATH

    def save_game(self, path=None):
        if self.player is None or self.tilemap is None:
            return False
        self.meta = self.player.to_meta_dict()
        map_name = os.path.splitext(os.path.basename(self.current_map_path))[0]
        run_data = self.player.to_run_dict(map_name)
        self.write_save_file(self.meta, run_data, path)
        self.show_notification(SAVE_MESSAGE, settings.NOTIFICATION_DURATION)
        return True

    def clear_run_save(self, path=None):
        if self.player is not None:
            self.meta = self.player.to_meta_dict()
        else:
            self.refresh_save_status(path)
        self.write_save_file(self.meta, None, path)

    def load_game(self, path=None):
        save_path = path or settings.SAVE_PATH
        data = self.read_save_file(save_path)
        if not isinstance(data, dict):
            self.show_notification(NO_SAVE_MESSAGE, settings.NOTIFICATION_DURATION)
            return False
        if "meta" in data:
            self.meta = self.normalize_meta(data.get("meta"))
            if save_path == settings.SAVE_PATH:
                self.disk_meta_snapshot = copy.deepcopy(self.meta)
        run_data = data.get("run")
        if not isinstance(run_data, dict):
            if save_path == settings.SAVE_PATH:
                self.saved_run_available = False
            self.show_notification(NO_SAVE_MESSAGE, settings.NOTIFICATION_DURATION)
            return False
        try:
            map_ref = run_data.get("map_name") or run_data.get("map")
            map_path = self.resolve_map_path(map_ref)
            temp_tilemap = TileMap(map_path)
            spawn_x, spawn_y = temp_tilemap.spawn_pixels
            x = float(run_data.get("x", spawn_x))
            y = float(run_data.get("y", spawn_y))
        except (OSError, ValueError, TypeError, KeyError):
            self.show_notification(NO_SAVE_MESSAGE, settings.NOTIFICATION_DURATION)
            return False
        self.current_map_path = map_path
        self.tilemap = temp_tilemap
        self.player = Player(x, y)
        self.player.apply_meta(self.meta)
        self.player.apply_run_dict(run_data)
        self.player.velocity = pygame.Vector2(0, 0)
        self.enemies = []
        self.entities = [self.player]
        self.setup_pet(apply_bonus=False)
        self.camera = Camera(settings.BASE_WIDTH, settings.BASE_HEIGHT,
                             self.tilemap.pixel_width, self.tilemap.pixel_height)
        self.camera.snap_to(self.player.center)
        if save_path == settings.SAVE_PATH:
            self.saved_run_available = True
            self.save_signature = self.file_signature(save_path)
        if self.player.hp <= 0:
            self.trigger_gameover()
            return False
        self.state = GameState.PLAYING
        self.show_notification(LOAD_MESSAGE, settings.NOTIFICATION_DURATION)
        return True

    def trigger_gameover(self):
        if self.player:
            self.player.velocity = pygame.Vector2(0, 0)
        self.clear_run_save()
        self.notification_text = DEATH_MESSAGE
        self.notification_timer = 0.0
        print(DEATH_MESSAGE)
        self.state = GameState.GAMEOVER

    def check_gameover(self):
        if self.player and self.player.hp <= 0:
            self.trigger_gameover()
            return True
        return False

    def update_notification(self, dt):
        if self.notification_timer <= 0.0:
            return
        self.notification_timer = max(0.0, self.notification_timer - dt)
        if self.notification_timer == 0.0 and self.state != GameState.GAMEOVER:
            self.notification_text = ""

    def update(self, dt):
        self.update_notification(dt)
        if self.state == GameState.MENU:
            self.menu.update(dt)
        elif self.state == GameState.PLAYING:
            self.update_world(dt)
        elif self.state == GameState.GAMEOVER and self.gameover_screen and hasattr(self.gameover_screen, "update"):
            self.gameover_screen.update(dt)

    def update_world(self, dt):
        if self.check_gameover():
            return
        for entity in self.entities:
            entity.update(dt, self.tilemap)
        for enemy in self.enemies:
            if enemy not in self.entities and hasattr(enemy, "update"):
                enemy.update(dt, self.tilemap)
        if self.pet is not None:
            self.pet.update(dt, self.player, self.collect_enemies(), self.tilemap)
        self.camera.update(self.player.center, dt)
        self.check_gameover()

    def draw(self):
        if self.state == GameState.MENU:
            self.menu.draw(self.canvas)
            if self.has_saved_run():
                cont_text = hud_ui.render_text(self.notice_font, "L: TIEP TUC GAME", settings.COLOR_TITLE)
                hud_ui.blit_centered(self.canvas, cont_text, 124)
            self.draw_notification()
            return
        if self.tilemap and self.player:
            self.draw_world()
            self.hud.draw(self.canvas, self.player)
        else:
            self.canvas.fill(settings.COLOR_VOID)
        if self.state == GameState.PAUSE:
            self.pause_screen.draw(self.canvas)
        elif self.state == GameState.GAMEOVER:
            self.draw_gameover()
        if self.state != GameState.GAMEOVER:
            self.draw_notification()

    def draw_notification(self):
        if self.notification_timer <= 0.0 or not self.notification_text:
            return
        text_surf = hud_ui.render_text(self.notice_font, self.notification_text, settings.COLOR_TITLE)
        box = text_surf.get_rect(midtop=(settings.BASE_WIDTH // 2, 24)).inflate(12, 6)
        self.canvas.fill(settings.COLOR_VOID, box)
        pygame.draw.rect(self.canvas, settings.COLOR_TITLE, box, 1)
        self.canvas.blit(text_surf, text_surf.get_rect(center=box.center))

    def draw_gameover(self):
        if self.gameover_screen:
            self.gameover_screen.draw(self.canvas)
            return
        self.canvas.blit(self.pause_screen.overlay, (0, 0))
        title = hud_ui.render_text(self.gameover_title_font, "GAME OVER", settings.COLOR_HP)
        hud_ui.blit_centered(self.canvas, title, 46)
        death_msg = hud_ui.render_text(self.notice_font, DEATH_MESSAGE, settings.COLOR_TITLE)
        hud_ui.blit_centered(self.canvas, death_msg, 82)
        restart = hud_ui.render_text(self.gameover_text_font, "R: CHOI LAI VOI CHARM CU", settings.COLOR_TEXT)
        hud_ui.blit_centered(self.canvas, restart, 106)
        menu_hint = hud_ui.render_text(self.gameover_text_font, "Q: MAIN MENU", settings.COLOR_TEXT_DIM)
        hud_ui.blit_centered(self.canvas, menu_hint, 124)

    def draw_world(self):
        self.canvas.fill(settings.COLOR_VOID)
        self.tilemap.draw_ground(self.canvas, self.camera)
        self.tilemap.draw_collision(self.canvas, self.camera)
        renderables = list(self.entities)
        for enemy in self.enemies:
            if enemy not in renderables:
                renderables.append(enemy)
        if self.pet is not None:
            renderables.append(self.pet)
        for item in sorted(renderables, key=lambda obj: obj.hitbox.bottom):
            if item is self.pet:
                item.draw(self.canvas, self.camera, include_projectiles=False)
            else:
                item.draw(self.canvas, self.camera)
        if self.pet is not None:
            self.pet.draw_projectiles(self.canvas, self.camera)

    def present(self):
        pygame.transform.scale(self.canvas, self.window.get_size(), self.window)
        pygame.display.flip()
