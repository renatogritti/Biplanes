"""
MODERN BIPLANES: WW1 EDITION
Módulo: utils.py
Descrição: Funções utilitárias para processamento de imagens e efeitos visuais.
Autor: Renato Gritti
Data: 2026-04-12
"""

import pygame
from src.constants import WHITE, BLACK

def clean_transparency(surface, color=WHITE, threshold=20):
    """
    Remove pixels que coincidem com a cor alvo (dentro de uma margem de tolerância) 
    e aplica um suavizamento nas bordas usando distância Euclidiana.
    
    Args:
        surface (pygame.Surface): A superfície da imagem a ser processada.
        color (tuple): A cor alvo para tornar transparente (padrão é BRANCO).
        threshold (int): Limite de tolerância para a detecção da cor.
        
    Returns:
        pygame.Surface: A superfície com transparência limpa e bordas suavizadas.
    """
    surface = surface.convert_alpha()
    width, height = surface.get_size()
    
    # Componentes da cor alvo
    tr, tg, tb = color
    
    for x in range(width):
        for y in range(height):
            r, g, b, a = surface.get_at((x, y))
            
            # Cálculo da distância Euclidiana entre a cor do pixel e a cor alvo
            dist = ((r - tr)**2 + (g - tg)**2 + (b - tb)**2)**0.5
            
            if dist < threshold:
                # Cor muito próxima do alvo: torna totalmente transparente
                surface.set_at((x, y), (0, 0, 0, 0))
            elif dist < threshold + 30:
                # Suavização de borda: ajusta o alpha gradualmente
                alpha_factor = (dist - threshold) / 30
                surface.set_at((x, y), (r, g, b, int(a * alpha_factor)))
                
    return surface
