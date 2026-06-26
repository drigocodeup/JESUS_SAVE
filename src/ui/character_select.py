import pygame
from src.utils import load_character_image  # Importa a função para carregar as imagens

# Configurações (mesmas do main/game.py – ajuste se necessário)
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60
PREVIEW_SIZE = 80  # Tamanho das imagens de preview no menu (quadradas)


def character_select(screen):
    """
    Menu de seleção de personagem para "Fuja da Vovó" com PREVIEWS DE IMAGENS.
    Opções: Letícia (0: lele.png), Jéssica (1: mamae.png), Miguel (2: nene.png), Rodrigo (3: papai.png).
    Navegação: Setas ↑/↓ para selecionar, Enter para confirmar.
    Retorna o índice (0-3) selecionado para usar em load_character_image().
    """
    font_title = pygame.font.Font(None, 60)
    font_option = pygame.font.Font(None, 50)
    font_small = pygame.font.Font(None, 30)

    # Mapeamento: nomes de exibição no menu (índices para utils.py)
    character_options = ["Letícia", "Jéssica", "Miguel", "Rodrigo"]
    current_selection_index = 0  # Começa com Letícia (índice 0)
    running = True

    # PRÉ-CARREGAR TODAS AS IMAGENS PARA PREVIEW (uma vez só, para otimizar)
    character_images = []
    for i in range(len(character_options)):
        img = load_character_image(i)  # Carrega lele.png (0), mamae.png (1), etc.
        # Escala para preview (mantém proporção, mas como são PNGs quadradas, fica ok)
        preview_img = pygame.transform.scale(img, (PREVIEW_SIZE, PREVIEW_SIZE))
        character_images.append(preview_img)
        print(f"Menu: Preview carregado para {character_options[i]} (índice {i})")

    clock = pygame.time.Clock()  # Para controlar FPS

    while running:
        screen.fill((0, 0, 0))  # Fundo preto

        # Título
        title_text = font_title.render("Escolha seu Personagem", True, (255, 255, 255))
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 100))
        screen.blit(title_text, title_rect)

        # Instruções
        instr_text = font_small.render("Use ↑/↓ para navegar, Enter para selecionar", True, (200, 200, 200))
        instr_rect = instr_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 80))
        screen.blit(instr_text, instr_rect)

        # Opções de personagem COM IMAGENS DE PREVIEW
        for i, char_name in enumerate(character_options):
            # Destaque no selecionado
            selected = (i == current_selection_index)
            text_color = (255, 255, 0) if selected else (255, 255, 255)  # Amarelo para selecionado

            # Posições: Imagem à esquerda, nome à direita
            img_x = SCREEN_WIDTH // 2 - 150  # Centro-esquerda para a imagem
            img_y = 200 + i * 80  # Espaçamento vertical maior para caber a imagem
            text_x = SCREEN_WIDTH // 2 + 50  # Centro-direita para o nome
            text_y = img_y + 10  # Nome ligeiramente acima do centro da imagem

            # Desenhar a imagem de preview
            screen.blit(character_images[i], (img_x, img_y))

            # Se selecionado, adicionar borda amarela na imagem (opcional, para destaque)
            if selected:
                pygame.draw.rect(screen, (255, 255, 0), (img_x - 2, img_y - 2, PREVIEW_SIZE + 4, PREVIEW_SIZE + 4), 3)

            # Desenhar o nome
            option_text = font_option.render(char_name, True, text_color)
            screen.blit(option_text, (text_x, text_y))

        pygame.display.flip()

        # Processar eventos
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()  # Sai do jogo se fechar a janela
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    current_selection_index = (current_selection_index - 1) % len(character_options)
                elif event.key == pygame.K_DOWN:
                    current_selection_index = (current_selection_index + 1) % len(character_options)
                elif event.key == pygame.K_RETURN:  # Enter para selecionar
                    selected_name = character_options[current_selection_index]
                    print(
                        f"Menu: Personagem selecionado: {selected_name} (índice {current_selection_index}) - Imagem: {['lele.png', 'mamae.png', 'nene.png', 'papai.png'][current_selection_index]}")
                    running = False
                    return current_selection_index  # Retorna o índice (0-3)

        clock.tick(FPS)  # Controla FPS para não sobrecarregar CPU

    # Se sair sem selecionar (improvável), retorna default 0 (Letícia)
    return 0