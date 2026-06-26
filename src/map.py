import pygame
import random
import math
from .items import Apple, Heart, QuestionMark, Cross, Coin

class Map:
    def __init__(self, map_file, tile_size):
        self.tile_size = tile_size
        self.grid = []
        self.walls = []
        self.items = []
        self.player_start_pos = (1, 1)  # Default
        self.jesus_start_pos = (18, 5)  # Default
        self.enemy_start_pos = (18, 8)  # Default
        self._parse_map(map_file)
        self._generate_walls()
        self._generate_initial_items()
        print(f"Mapa inicializado: P{self.player_start_pos}, J{self.jesus_start_pos}, E{self.enemy_start_pos}")

    def _parse_map(self, map_file):
        try:
            print(f"Tentando carregar {map_file}...")
            with open(map_file, 'r') as f:
                lines = f.readlines()

            # Remove linhas vazias e strip
            lines = [line.strip() for line in lines if line.strip()]

            if not lines:
                raise ValueError("Arquivo vazio ou sem linhas válidas!")

            print(f"Linhas lidas: {len(lines)}")

            # Padroniza para 20 chars por linha (preenche com '#' se curto, corta se longo)
            max_width = 20
            self.grid = []
            for i, line in enumerate(lines):
                if len(line) == 0:
                    line = '#' * max_width
                padded_line = line.ljust(max_width, '#')[:max_width]  # Preenche com #, corta se >20
                self.grid.append(list(padded_line))
                print(f"Linha {i}: len={len(padded_line)}")

            # Garante altura 11 (preenche com linhas de # se curto)
            while len(self.grid) < 11:
                self.grid.append(['#' for _ in range(max_width)])
                print("Adicionando linha default")

            # Garante largura 20 em todas linhas
            for y in range(len(self.grid)):
                while len(self.grid[y]) < max_width:
                    self.grid[y].append('#')
                self.grid[y] = self.grid[y][:max_width]  # Corta se >20

            height = len(self.grid)
            width = len(self.grid[0])

            print(f"Grid padronizado: {width}x{height}")

            # Procura starts (substitui por .)
            found_p, found_j, found_e = False, False, False
            for y in range(height):
                for x in range(width):
                    char = self.grid[y][x]
                    if char == 'P':
                        self.player_start_pos = (x, y)
                        self.grid[y][x] = '.'
                        found_p = True
                    elif char == 'J':
                        self.jesus_start_pos = (x, y)
                        self.grid[y][x] = '.'
                        found_j = True
                    elif char == 'E':
                        self.enemy_start_pos = (x, y)
                        self.grid[y][x] = '.'
                        found_e = True

            if not found_p or not found_j or not found_e:
                print("Aviso: Nem todos starts encontrados, usando defaults")

            print(f"Mapa carregado: {width}x{height}, starts: P({self.player_start_pos}), J({self.jesus_start_pos}), E({self.enemy_start_pos})")

        except FileNotFoundError:
            print(f"Erro: Arquivo {map_file} não encontrado. Usando mapa default.")
            self._create_default_map()
        except Exception as e:
            print(f"Erro ao parsear mapa: {e}. Usando mapa default.")
            self._create_default_map()

    def _create_default_map(self):
        """Mapa default simples se arquivo falhar."""
        print("Criando mapa default...")
        self.grid = [
            list("####################"),
            list("#P..................#"),
            list("#.#................#"),
            list("#.#................#"),
            list("#.###..............#"),
            list("#...#...#...#...#J#"),
            list("#.###..............#"),
            list("#.#................#"),
            list("#.########.......E#"),
            list("#..................#"),
            list("####################")
        ]
        self.player_start_pos = (1, 1)
        self.jesus_start_pos = (18, 5)
        self.enemy_start_pos = (18, 8)
        print("Mapa default criado.")

    def _generate_walls(self):
        """Gera rects de paredes para colisão."""
        self.walls = []
        for y in range(len(self.grid)):
            for x in range(len(self.grid[y])):
                if self.grid[y][x] == '#':
                    wall_rect = pygame.Rect(x * self.tile_size, y * self.tile_size, self.tile_size, self.tile_size)
                    self.walls.append(wall_rect)
        print(f"Paredes geradas: {len(self.walls)}")

    def _generate_initial_items(self):
        """Gera itens iniciais em posições livres."""
        item_positions = []
        for y in range(len(self.grid)):
            for x in range(len(self.grid[y])):
                if self.grid[y][x] == '.':
                    item_positions.append((x * self.tile_size + self.tile_size // 2 - 10, y * self.tile_size + self.tile_size // 2 - 10))
        random.shuffle(item_positions)
        num_items = min(len(item_positions) // 2, 10)  # Máx 10 itens iniciais
        self.items = []
        for i in range(num_items):
            pos = item_positions[i]
            item_choices = [Coin, Apple, Heart, QuestionMark, Cross]
            weights = [0.6, 0.15, 0.15, 0.05, 0.05]
            chosen_class = random.choices(item_choices, weights=weights, k=1)[0]
            self.items.append(chosen_class(pos[0], pos[1]))
        print(f"Itens iniciais gerados: {len(self.items)}")

    def is_wall(self, rect):
        """Verifica colisão com parede."""
        for wall in self.walls:
            if rect.colliderect(wall):
                return True
        return False

    def is_free_tile(self, tile_x, tile_y):
        """Tile livre?"""
        if 0 <= tile_x < len(self.grid[0]) and 0 <= tile_y < len(self.grid):
            return self.grid[tile_y][tile_x] != '#'
        return False

    def get_tile_at_pos(self, pos):
        """Tile na posição."""
        tile_x = int(pos[0] // self.tile_size)
        tile_y = int(pos[1] // self.tile_size)
        return (tile_x, tile_y)

    def remove_item(self, pos):
        """Remove item próximo à posição."""
        for item in self.items[:]:
            if math.dist((item.x, item.y), pos) < self.tile_size:
                self.items.remove(item)
                print("Item removido do mapa")
                break

    def draw(self, screen):
        """Desenha o mapa."""
        for wall in self.walls:
            pygame.draw.rect(screen, (0, 0, 255), wall)  # Azul para paredes