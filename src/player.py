import pygame
import time
from .utils import load_image

class Player(pygame.sprite.Sprite):
    def __init__(self, x, y, image_input, speed=6):  # Speed 6 para fluido
        super().__init__()
        # Verifica se image_input é string ou Surface
        if isinstance(image_input, str):
            self.image = load_image(image_input)
        else:
            self.image = image_input
        self.rect = self.image.get_rect(topleft=(x, y))
        self.base_speed = speed
        self.current_speed = speed
        self.speed_effect_end_time = 0
        self.score = 0
        self.dx = 0
        self.dy = 0

    def handle_input(self):
        self.dx = 0
        self.dy = 0
        keys = pygame.key.get_pressed()
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.dy = -1
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.dy = 1
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.dx = -1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.dx = 1

    def update(self, game_map):
        self.handle_input()
        # mover em X e Y separadamente; _move recebe (dx, dy, game_map)
        self._move(self.dx, 0, game_map)
        self._move(0, self.dy, game_map)
        self._check_speed_effect()

    def _move(self, dx, dy, game_map):
        if dx != 0 or dy != 0:
            # Debug: Print tentativa de movimento
            new_rect = self.rect.move(dx * self.current_speed, dy * self.current_speed)
            collision = game_map.is_wall(new_rect)
            print(f"Player move attempted: dx={dx}, dy={dy}, speed={self.current_speed}, collision={collision}, new_pos={new_rect.topleft}")
            if not collision:
                self.rect = new_rect
        # Clamp à tela (permita bordas)
        self.rect.clamp_ip(pygame.Rect(0, 0, 800 - self.rect.width, 600 - self.rect.height))

    def _check_speed_effect(self):
        # Corrige efeito de tempo da alteração de velocidade
        if time.time() > self.speed_effect_end_time and self.current_speed != self.base_speed:
            self.current_speed = self.base_speed

    def apply_speed_effect(self, speed_change, duration):
        # Aplica efeito e define tempo de término
        self.current_speed = max(2, self.base_speed + speed_change)
        self.speed_effect_end_time = time.time() + duration
