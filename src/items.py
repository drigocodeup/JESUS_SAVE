import pygame
from .utils import load_image

class Item:
    def __init__(self, x, y, image_path, item_type, size=(20, 20)):
        self.x = x
        self.y = y
        self.type = item_type
        self.image = load_image(image_path, size=size, fallback_color=self._get_fallback_color())
        self.rect = self.image.get_rect(topleft=(x, y))

    def _get_fallback_color(self):
        colors = {
            "apple": (255, 0, 0),
            "heart": (255, 192, 203),
            "question_mark": (128, 128, 128),
            "cross": (0, 0, 0),
            "coin": (255, 255, 0)
        }
        return colors.get(self.type, (255, 255, 255))

    def draw(self, screen):
        screen.blit(self.image, self.rect)

    def get_effect(self):
        raise NotImplementedError

class Apple(Item):
    def __init__(self, x, y):
        super().__init__(x, y, "assets/items/apple.png", "apple")

    def get_effect(self):
        return {"speed_change": -2, "duration": 5}

class Heart(Item):
    def __init__(self, x, y):
        super().__init__(x, y, "assets/items/heart.png", "heart")

    def get_effect(self):
        return {"speed_change": 2, "duration": 5}

class QuestionMark(Item):
    def __init__(self, x, y):
        super().__init__(x, y, "assets/items/question-mark.png", "question_mark")

    def get_effect(self):
        return {"action": "swap_item_type"}

class Cross(Item):
    def __init__(self, x, y):
        super().__init__(x, y, "assets/items/cross.png", "cross")

    def get_effect(self):
        return {"action": "swap_player_positions"}

class Coin(Item):
    def __init__(self, x, y):
        super().__init__(x, y, "assets/items/coin.jpg", "coin")

    def get_effect(self):
        return {"score": 10}