"""
MODERN BIPLANES: WW1 EDITION
Módulo: bullet.py
Descrição: Gerenciamento dos projéteis disparados pelos aviões.
Autor: Renato Gritti
Data: 2026-04-12
"""

import pygame
from src.constants import *
from config import COMBAT

class Bullet(pygame.sprite.Sprite):
    """
    Representa um projétil disparado por um avião.
    Possui tempo de vida limitado e velocidade constante.
    """
    def __init__(self, pos, vel, owner_color):
        """
        Inicializa o projétil.
        
        Args:
            pos (tuple): Posição inicial (x, y).
            vel (pygame.Vector2): Vetor de velocidade.
            owner_color (tuple): Cor do avião que disparou (para evitar fogo amigo).
        """
        super().__init__()
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2(vel)
        self.owner_color = owner_color
        # Usa o tempo de vida definido no config
        self.lifetime = COMBAT['BULLET_LIFETIME']
        
        self.image = pygame.Surface((4, 4))
        self.image.fill(WHITE)
        self.rect = self.image.get_rect(center=self.pos)
        
    def update(self):
        """Atualiza a posição do projétil e gerencia seu tempo de vida."""
        self.pos += self.vel
        self.lifetime -= 1
        
        # Projéteis não fazem "wrap" na tela; são removidos se saírem dos limites
        if (self.pos.x > SCREEN_WIDTH or self.pos.x < 0 or 
            self.pos.y > SCREEN_HEIGHT or self.pos.y < 0):
            self.kill()
        
        self.rect.center = self.pos
        
        if self.lifetime <= 0:
            self.kill()
