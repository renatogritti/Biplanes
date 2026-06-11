"""
MODERN BIPLANES: WW1 EDITION
Módulo: balloon.py
Descrição: Gerenciamento do balão de observação (alvo flutuante).
Autor: Renato Gritti
Data: 2026-04-12
"""

import pygame
import random
import math
from src.constants import *
from config import IMG_PATHS, BALLOON
from src.utils import clean_transparency

class Balloon(pygame.sprite.Sprite):
    """
    Representa um balão de observação que flutua verticalmente.
    Utiliza um sistema de cache para evitar quedas de performance ao nascer.
    """
    # Cache de classe para prevenir travamentos (lag spikes) no spawn
    _cached_image = None

    def __init__(self):
        """Inicializa o balão, carregando a imagem do cache ou do disco se necessário."""
        super().__init__()
        
        if Balloon._cached_image is None:
            # Carrega e processa a imagem APENAS UMA VEZ usando o caminho do config
            img = pygame.image.load(IMG_PATHS['balloon']).convert()
            img.set_colorkey(WHITE)
            img = clean_transparency(img)
            
            # Redimensiona mantendo a proporção original, usando valor do config
            orig_w, orig_h = img.get_size()
            target_h = BALLOON['TARGET_HEIGHT']
            target_w = int(orig_w * (target_h / orig_h))
            Balloon._cached_image = pygame.transform.scale(img, (target_w, target_h))
            
        self.image = Balloon._cached_image
        self.rect = self.image.get_rect()
        
        # Inicia no fundo da tela, próximo à torre (meio do mapa)
        self.pos = pygame.Vector2(SCREEN_WIDTH // 2, SCREEN_HEIGHT)
        self.rect.center = self.pos
        self.speed = BALLOON['SPEED']
        
    def update(self):
        """Atualiza a subida do balão e o balanço lateral suave."""
        # Flutua para cima
        self.pos.y -= self.speed
        # Movimento senoidal suave para os lados
        self.pos.x += math.sin(pygame.time.get_ticks() * 0.005) * 0.5
        
        self.rect.center = self.pos
        
        # Remove o balão se ele sair pelo topo da tela
        if self.pos.y < -50:
            self.kill()
