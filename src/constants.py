"""
MODERN BIPLANES: WW1 EDITION
Módulo: constants.py
Descrição: Definições de constantes técnicas imutáveis, cores básicas e enums de estado.
Autor: Renato Gritti
Data: 2026-04-12
"""

import pygame

# --- CONFIGURAÇÕES DE TELA (HARDWARE-LIKE) ---
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60
GROUND_Y = SCREEN_HEIGHT - 60 

# --- PALETA DE CORES ESTÁTICA ---
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (220, 20, 60)
BLUE = (30, 144, 255)
GRAY = (100, 100, 100)
HEALTH_GREEN = (50, 205, 50)
HEALTH_RED = (255, 69, 0)

# --- ESTADOS DO JOGO (ENUMS) ---
MENU = 0
PLAYING_1P = 1
PLAYING_2P = 2
PLAYING_TEST = 3
GAME_OVER = 4
