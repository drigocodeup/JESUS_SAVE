import pygame
import random
import time
import json
import os
import math
from .player import Player
from .items import Apple, Heart, QuestionMark, Cross, Coin
from .map import Map
from .ai_enemy import AIEnemy
from .ai_friend import AIFriend
from .utils import load_image

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60
TILE_SIZE = 40
ITEM_SPAWN_INTERVAL = 3000  # 3 segundos


# ... (imports mantidos)

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Jesusescape")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.running = True
        self.state = "MENU"  # "MENU", "PLAYING", "GAME_OVER", "WIN"
        self.start_time = 0
        self.high_score_saved = False

        base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.high_scores_file = os.path.join(base_path, "high_scores.json")
        self.assets_path = os.path.join(base_path, "assets")
        self.data_path = os.path.join(base_path, "data")

        # Carregamos os assets uma vez, mas só criamos entidades no reset()
        self.player_img = load_image(os.path.join(self.assets_path, "characters", "user.png"), fallback_color=(0, 0, 255))
        self.jesus_img = load_image(os.path.join(self.assets_path, "characters", "jesus.png"), fallback_color=(0, 255, 0))
        self.enemy_img = load_image(os.path.join(self.assets_path, "characters", "ai_enemy.png"), fallback_color=(255, 0, 0))

        self.reset_game()  # Inicializa tudo, mas só usaremos quando começar

    def reset_game(self):
        """Reinicia todos os componentes do jogo."""
        self.map = Map(os.path.join(self.data_path, "map1.txt"), TILE_SIZE)
        self.items = self.map.items.copy()

        self.player = Player(
            self.map.player_start_pos[0] * TILE_SIZE,
            self.map.player_start_pos[1] * TILE_SIZE,
            self.player_img,
            5
        )
        self.jesus = AIFriend(
            self.map.jesus_start_pos[0] * TILE_SIZE,
            self.map.jesus_start_pos[1] * TILE_SIZE,
            self.jesus_img,
            3,
            self.player
        )
        self.ai_enemy = AIEnemy(
            self.map.enemy_start_pos[0] * TILE_SIZE,
            self.map.enemy_start_pos[1] * TILE_SIZE,
            self.enemy_img,
            4
        )
        self.next_item_type_is_apple = True
        self.last_item_spawn_time = pygame.time.get_ticks()
        self.start_time = time.time()
        self.high_score_saved = False
        self.game_over = False
        self.win = False

    def generate_random_item(self):
        x = random.randint(0, SCREEN_WIDTH - 30)
        y = random.randint(0, SCREEN_HEIGHT - 30)
        tile_x, tile_y = x // TILE_SIZE, y // TILE_SIZE
        if 0 <= tile_x < len(self.map.grid[0]) and 0 <= tile_y < len(self.map.grid) and self.map.is_free_tile(tile_x, tile_y):
            item_choices = [Coin, Apple, Heart, QuestionMark, Cross]
            weights = [0.6, 0.15, 0.15, 0.05, 0.05]
            chosen_class = random.choices(item_choices, weights=weights, k=1)[0]
            if chosen_class == Apple and not self.next_item_type_is_apple:
                chosen_class = Heart
            elif chosen_class == Heart and self.next_item_type_is_apple:
                chosen_class = Apple
            return chosen_class(x, y)
        return None

    def handle_collisions(self):
        items_to_remove = []
        for item in self.items:
            if self.player.rect.colliderect(item.rect):
                effect = item.get_effect()
                if "speed_change" in effect:
                    self.player.apply_speed_effect(effect["speed_change"], effect["duration"])
                    print(f"Velocidade alterada: {effect['speed_change']} por {effect['duration']}s")
                elif "action" in effect:
                    if effect["action"] == "swap_item_type":
                        self.next_item_type_is_apple = not self.next_item_type_is_apple
                        print("Tipo de itens futuros trocado!")
                    elif effect["action"] == "swap_player_positions":
                        self.player.rect.topleft, self.jesus.rect.topleft = self.jesus.rect.topleft, self.player.rect.topleft
                        print("Posições trocadas: Player <-> Jesus!")
                if item.type == "coin":
                    self.player.score += 10
                    print(f"Item coletado: {item.type}, score +10 (total: {self.player.score})")
                items_to_remove.append(item)

        for item in items_to_remove:
            self.items.remove(item)
            self.map.remove_item(item.rect.topleft)

        if self.ai_enemy.rect.colliderect(self.player.rect):
            self.state = "GAME_OVER"
            print("Game Over: Colisão com enemy!")

        if len(self.items) == 0:
            self.state = "WIN"
            print("Win: Todos itens coletados!")

    def update(self):
        if self.state != "PLAYING":
            return

        self.player.update(self.map)
        self.jesus.update(self.player.rect.center, self.map, self.items)
        self.ai_enemy.update(self.player.rect.center, self.map)

        current_time = pygame.time.get_ticks()
        if current_time - self.last_item_spawn_time > ITEM_SPAWN_INTERVAL:
            new_item = self.generate_random_item()
            if new_item:
                self.items.append(new_item)
                print(f"Novo item gerado: {new_item.type} at ({new_item.x}, {new_item.y})")
            self.last_item_spawn_time = current_time

        self.handle_collisions()

    def draw(self):
        self.screen.fill((0, 0, 0))

        if self.state == "MENU":
            title = self.font.render("JESUS ESCAPE", True, (0, 255, 0))
            start = self.font.render("Pressione ENTER para jogar", True, (255, 255, 255))
            quit_text = self.font.render("ESC para sair", True, (200, 200, 200))
            self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 200))
            self.screen.blit(start, (SCREEN_WIDTH // 2 - start.get_width() // 2, 300))
            self.screen.blit(quit_text, (SCREEN_WIDTH // 2 - quit_text.get_width() // 2, 350))

        elif self.state == "PLAYING":
            self.map.draw(self.screen)
            for item in self.items:
                item.draw(self.screen)
            self.screen.blit(self.player.image, self.player.rect)
            self.screen.blit(self.jesus.image, self.jesus.rect)
            self.screen.blit(self.ai_enemy.image, self.ai_enemy.rect)

            pygame.draw.rect(self.screen, (0, 0, 255), self.player.rect, 2)
            pygame.draw.rect(self.screen, (0, 255, 0), self.jesus.rect, 2)
            pygame.draw.rect(self.screen, (255, 0, 0), self.ai_enemy.rect, 2)

            score_text = self.font.render(f"Score: {self.player.score}", True, (255, 255, 255))
            time_text = self.font.render(f"Time: {int(time.time() - self.start_time)}s", True, (255, 255, 255))
            self.screen.blit(score_text, (10, 10))
            self.screen.blit(time_text, (10, 50))

        elif self.state in ("GAME_OVER", "WIN"):
            if self.state == "GAME_OVER":
                msg = self.font.render("Game Over! Inimiga pegou você!", True, (255, 0, 0))
            else:
                msg = self.font.render("Vitória! Todos itens coletados!", True, (0, 255, 0))
            restart = self.font.render("Pressione R para reiniciar", True, (255, 255, 255))
            quit_text = self.font.render("ESC para sair", True, (200, 200, 200))

            self.screen.blit(msg, (SCREEN_WIDTH // 2 - msg.get_width() // 2, 250))
            self.screen.blit(restart, (SCREEN_WIDTH // 2 - restart.get_width() // 2, 300))
            self.screen.blit(quit_text, (SCREEN_WIDTH // 2 - quit_text.get_width() // 2, 350))

            if not self.high_score_saved:
                self.save_high_score()
                self.high_score_saved = True

        pygame.display.flip()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False

                elif self.state == "MENU" and event.key == pygame.K_RETURN:
                    self.state = "PLAYING"
                    self.reset_game()

                elif self.state in ("GAME_OVER", "WIN") and event.key == pygame.K_r:
                    self.state = "PLAYING"
                    self.reset_game()

    def save_high_score(self):
        total_score = self.player.score + int(time.time() - self.start_time) * 10
        try:
            with open(self.high_scores_file, 'r') as f:
                scores = json.load(f)
        except FileNotFoundError:
            scores = []

        scores.append({"score": total_score, "time": int(time.time() - self.start_time), "player": "Human"})
        scores = sorted(scores, key=lambda x: x.get('score', 0), reverse=True)[:5]

        with open(self.high_scores_file, 'w') as f:
            json.dump(scores, f, indent=4)
        print(f"High score salvo: {total_score}")

    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)

        pygame.quit()