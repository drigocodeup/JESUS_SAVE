import pygame
import os

def load_image(path, size=(30, 30), fallback_color=(255, 255, 255)):
    """
    Carrega imagem ou cria fallback colorido se não existir.
    """
    full_path = os.path.normpath(path)
    if os.path.exists(full_path):
        try:
            image = pygame.image.load(full_path).convert_alpha()
            return pygame.transform.scale(image, size)
        except pygame.error as e:
            print(f"Erro ao carregar {full_path}: {e}. Usando fallback.")
    else:
        print(f"Arquivo não encontrado: {full_path}. Usando fallback {fallback_color}.")
    
    # Fallback: Surface colorida
    surface = pygame.Surface(size)
    surface.fill(fallback_color)
    return surface