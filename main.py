"""
MODERN BIPLANES: WW1 EDITION
Módulo: main.py
Descrição: Ponto de entrada do jogo. Inicializa o Pygame e gerencia o loop principal.
Autor: Renato Gritti
Data: 2026-04-12
"""

import pygame
import sys
from src.constants import *
from src.game import Game

def main():
    """Função principal que inicializa o sistema e controla o loop de eventos."""
    pygame.init()
    
    # Configuração da Janela
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Modern Biplanes: WW1 Edition")
    clock = pygame.time.Clock()
    
    # Inicialização do Motor do Jogo
    game = Game(screen)
    
    running = True
    while running:
        # Gerenciamento de Eventos de Entrada
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if event.type == pygame.KEYDOWN:
                # Navegação no Menu
                if game.state == MENU:
                    if event.key == pygame.K_1:
                        game.start_game(PLAYING_1P)
                    elif event.key == pygame.K_2:
                        game.start_game(PLAYING_2P)
                    elif event.key == pygame.K_3:
                        game.start_game(PLAYING_TEST)
                # Reinício ou Menu após fim de jogo/morte
                elif game.state == GAME_OVER or not game.p1.alive or (game.p2 and not game.p2.alive):
                    if event.key == pygame.K_r:
                        game.start_game(game.state)
                    elif event.key == pygame.K_m:
                        game.state = MENU
        
        # Atualização da Lógica do Jogo
        game.update()
        
        # Renderização da Moldura (Frame)
        game.draw()
        
        pygame.display.flip()
        clock.tick(FPS)
        
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
