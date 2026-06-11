"""
MODERN BIPLANES: WW1 EDITION
Módulo: config.py
Descrição: Central de configurações ajustáveis, caminhos de assets e parâmetros de balanceamento.
Autor: Renato Gritti
Data: 2026-04-12
"""

import os

# --- CAMINHOS DE ASSETS ---
ASSETS_DIR = "assets"
IMAGES_DIR = os.path.join(ASSETS_DIR, "images")
SOUNDS_DIR = os.path.join(ASSETS_DIR, "sounds")

# Imagens
IMG_PATHS = {
    'plane_red': os.path.join(IMAGES_DIR, "plane_red.png"),
    'plane_blue': os.path.join(IMAGES_DIR, "plane_blue.png"),
    'cloud': os.path.join(IMAGES_DIR, "cloud.png"),
    'mountains': os.path.join(IMAGES_DIR, "mountain_range.png"),
    'tower': os.path.join(IMAGES_DIR, "tower.png"),
    'balloon': os.path.join(IMAGES_DIR, "balloon.png")
}

# Sons
SND_PATHS = {
    'motor': os.path.join(SOUNDS_DIR, "motor.wav"),
    'shoot': os.path.join(SOUNDS_DIR, "shoot.wav")
}

# --- CONFIGURAÇÕES DE JOGO (BALANCEAMENTO) ---
# Física
PHYSICS = {
    'GRAVITY': 0.035,
    'LIFT_COEFF': 0.15,
    'DRAG_COEFF': 0.02,
    'THRUST_ACCEL': 0.015,
    'MAX_THRUST': 2.5,
    'ROTATION_SPEED': 1.4,
    'MIN_STALL_SPEED': 0.8,
    'TAKEOFF_SPEED': 1.2
}

# Combate
COMBAT = {
    'BULLET_SPEED': 8.0,
    'BULLET_LIFETIME': 120,
    'FIRE_RATE': 20,
    'WIN_SCORE': 15
}

# Alvos (Balão)
BALLOON = {
    'SPAWN_RATE': 600,
    'SPEED': 0.6,
    'TARGET_HEIGHT': 70
}

# --- CONFIGURAÇÕES DE UI E TELA ---
# Cores e Fontes movidas de constants para cá se forem "parâmetros"
UI = {
    'SCORE_CIRCLE_RADIUS': 40,
    'SCORE_MARGIN': 20,
    'OVERLAY_ALPHA': 150
}
