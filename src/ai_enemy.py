import pygame
import math
from collections import deque
import random
from .utils import load_image

# Constantes hardcoded
TILE_SIZE = 40
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

class AIEnemy:
    def __init__(self, start_x, start_y, image_input, speed=4):
        # Verifica se image_input é string ou Surface
        if isinstance(image_input, str):
            self.image = load_image(image_input, fallback_color=(255, 0, 0))  # Vermelho
        else:
            self.image = image_input
        self.rect = self.image.get_rect(topleft=(start_x, start_y))
        self.rect.x = round(self.rect.x / TILE_SIZE) * TILE_SIZE
        self.rect.y = round(self.rect.y / TILE_SIZE) * TILE_SIZE
        self.rect.x = max(0, min(self.rect.x, SCREEN_WIDTH - 30))
        self.rect.y = max(0, min(self.rect.y, SCREEN_HEIGHT - 30))
        self.speed = speed
        self.path = []
        self.path_index = 0
        self.update_timer = 0
        self.stuck_counter = 0
        self.last_pos = self.rect.center
        self.last_path_len = 0

    def find_path(self, start_tile, goal_tile, map_obj):
        if start_tile == goal_tile:
            return []
        if not map_obj.grid:
            return []

        width, height = len(map_obj.grid[0]), len(map_obj.grid)
        visited = [[False] * width for _ in range(height)]
        parent = [[None] * width for _ in range(height)]

        queue = deque([start_tile])
        visited[start_tile[1]][start_tile[0]] = True

        directions = [(0, -1), (1, 0), (0, 1), (-1, 0)]

        found = False
        while queue:
            current = queue.popleft()
            if current == goal_tile:
                found = True
                break

            for dx, dy in directions:
                next_tile = (current[0] + dx, current[1] + dy)
                if (0 <= next_tile[0] < width and 0 <= next_tile[1] < height and
                        not visited[next_tile[1]][next_tile[0]] and map_obj.is_free_tile(next_tile[0], next_tile[1])):
                    queue.append(next_tile)
                    visited[next_tile[1]][next_tile[0]] = True
                    parent[next_tile[1]][next_tile[0]] = current

        if not found:
            return []

        path = []
        current = goal_tile
        while current != start_tile:
            path.append(current)
            current = parent[current[1]][current[0]]
        path.reverse()
        return path

    def get_free_direction(self, map_obj):
        current_tile = map_obj.get_tile_at_pos(self.rect.center)
        directions = [(0, -1), (1, 0), (0, 1), (-1, 0)]
        random.shuffle(directions)
        for dx, dy in directions:
            next_tile = (current_tile[0] + dx, current_tile[1] + dy)
            if map_obj.is_free_tile(next_tile[0], next_tile[1]):
                return pygame.Vector2(dx * self.speed, dy * self.speed)
        return pygame.Vector2(0, 0)

    def update(self, player_pos, map_obj):
        self.update_timer += 1
        current_pos = self.rect.center
        moved = math.dist(current_pos, self.last_pos) > 2
        self.last_pos = current_pos

        if not moved:
            self.stuck_counter += 1
        else:
            self.stuck_counter = max(0, self.stuck_counter - 1)

        recalculate = (self.update_timer >= 6 or not self.path or self.stuck_counter > 15)
        if recalculate:
            player_tile = map_obj.get_tile_at_pos(player_pos)
            enemy_tile = map_obj.get_tile_at_pos(self.rect.center)
            new_path = self.find_path(enemy_tile, player_tile, map_obj)
            if len(new_path) != self.last_path_len:
                self.last_path_len = len(new_path)
            self.path = new_path
            self.path_index = 0
            self.update_timer = 0
            if self.stuck_counter > 15:
                self.stuck_counter = 0

        direction = pygame.Vector2(0, 0)
        if self.path and self.path_index < len(self.path):
            next_tile = self.path[self.path_index]
            next_pos = (next_tile[0] * TILE_SIZE + TILE_SIZE // 2, next_tile[1] * TILE_SIZE + TILE_SIZE // 2)
            direction_vec = pygame.Vector2(next_pos) - pygame.Vector2(self.rect.center)
            dist_to_next = direction_vec.length()

            if dist_to_next > 0:
                direction = direction_vec.normalize()
                delta_x = direction.x * self.speed
                delta_y = direction.y * self.speed

                future_rect_x = self.rect.copy()
                future_rect_x.x += delta_x
                if not map_obj.is_wall(future_rect_x):
                    self.rect.x += delta_x

                future_rect_y = self.rect.copy()
                future_rect_y.y += delta_y
                if not map_obj.is_wall(future_rect_y):
                    self.rect.y += delta_y

                self.rect.x = max(0, min(self.rect.x, SCREEN_WIDTH - 30))
                self.rect.y = max(0, min(self.rect.y, SCREEN_HEIGHT - 30))

                if dist_to_next < TILE_SIZE / 4 and moved:
                    self.path_index += 1
            else:
                self.path_index += 1
                if self.path_index >= len(self.path):
                    self.path = []
        else:
            direction_vec = pygame.Vector2(player_pos) - pygame.Vector2(self.rect.center)
            if direction_vec.length() > 0:
                direction = direction_vec.normalize()
            else:
                direction = self.get_free_direction(map_obj).normalize() if self.get_free_direction(map_obj).length() > 0 else pygame.Vector2(0, 0)
