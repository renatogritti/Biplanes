"""
MODERN BIPLANES: WW1 EDITION
Módulo: plane.py
Descrição: Lógica de controle, física e renderização dos aviões biplanos.
Autor: Renato Gritti
Data: 2026-04-12
"""

import pygame
import math
from src.constants import *
from config import PHYSICS, COMBAT
from src.utils import clean_transparency

class Plane(pygame.sprite.Sprite):
    """
    Representa um avião biplano controlado pelo jogador ou IA.
    Gerencia física de voo, stall, pouso e disparos.
    """
    def __init__(self, x, y, image_path, color, controls, motor_sound=None, shoot_sound=None):
        """
        Inicializa o avião.
        
        Args:
            x (int): Posição X inicial.
            y (int): Posição Y inicial.
            image_path (str): Caminho para o arquivo de imagem.
            color (tuple): Cor identificadora do avião (RED/BLUE).
            controls (dict): Mapeamento de teclas de controle.
            motor_sound (pygame.mixer.Sound): Som do motor.
            shoot_sound (pygame.mixer.Sound): Som do disparo.
        """
        super().__init__()
        
        # Carregamento de imagem com limpeza de artefatos
        img = pygame.image.load(image_path).convert()
        img.set_colorkey(WHITE)
        img = clean_transparency(img)
        self.original_image = pygame.transform.scale(img, (60, 40))
        self.image = self.original_image
        self.rect = self.image.get_rect(center=(x, y))
        self.color = color
        self.controls = controls 

        # Configuração de Áudio
        self.motor_sound = motor_sound
        self.shoot_sound = shoot_sound
        self.channel = None
        if self.motor_sound:
            # Alocação forçada de canal para garantir que o motor sempre toque
            self.channel = pygame.mixer.find_channel(force=True)
            if self.channel:
                self.channel.play(self.motor_sound, loops=-1)
                self.channel.set_volume(0.1)

        # Variáveis de Física e Estado
        self.pos = pygame.Vector2(x, y)
        self.vel = pygame.Vector2(0, 0)
        self.angle = 0
        self.thrust = 0
        self.fire_cooldown = 0
        self.is_stalling = False
        self.is_on_ground = True
        self.alive = True

    def handle_input(self, keys):
        """Processa as entradas do teclado para controlar o avião."""
        if not self.alive: return
        
        if self.controls:
            # Controle de Inclinação (Pitch)
            if keys[self.controls['pitch_up']]:
                self.angle += PHYSICS['ROTATION_SPEED']
            if keys[self.controls['pitch_down']]:
                self.angle -= PHYSICS['ROTATION_SPEED']
                
            # Restrição de ângulo no solo para decolagem
            if self.is_on_ground:
                self.angle = max(0, min(self.angle, 20))

            # Controle de Potência (Thrust)
            if keys[self.controls['accel']]:
                self.thrust = min(self.thrust + PHYSICS['THRUST_ACCEL'], PHYSICS['MAX_THRUST'])
            elif keys[self.controls['decel']]:
                self.thrust = max(self.thrust - PHYSICS['THRUST_ACCEL'], 0)

    def apply_physics(self):
        """Aplica as forças de empuxo, sustentação, gravidade e arrasto."""
        if not self.alive:
            # Física de queda após destruição
            self.vel.y += PHYSICS['GRAVITY']
            self.pos += self.vel
            self.angle += 1 
            return

        rad = math.radians(self.angle)
        forward = pygame.Vector2(math.cos(rad), -math.sin(rad))
        
        # 1. Empuxo (Thrust)
        thrust_vec = forward * (self.thrust / PHYSICS['MAX_THRUST']) * PHYSICS['THRUST_ACCEL'] * 20
        speed = self.vel.length()
        
        # 2. Lógica de Solo e Sustentação
        if self.is_on_ground:
            # Atrito no solo
            ground_drag = self.vel * -0.1
            self.vel += thrust_vec + ground_drag
            self.vel.y = 0
            # Checagem de decolagem
            if speed > PHYSICS['TAKEOFF_SPEED'] and self.angle > 2:
                self.is_on_ground = False
            self.pos.y = GROUND_Y
        else:
            # MODELO DE VOO ARCADE COM STALL REALISTA
            lift_force = PHYSICS['GRAVITY'] * 1.15 
            
            # Checagem de Stall (Perda de sustentação)
            if speed < PHYSICS['MIN_STALL_SPEED']:
                self.is_stalling = True
            elif speed > PHYSICS['MIN_STALL_SPEED'] + 0.2:
                self.is_stalling = False

            if self.is_stalling:
                # Queda de Nariz: Perda de controle e o bico cai em direção ao solo
                target_stall_angle = -70 if abs(self.angle % 360) < 90 or abs(self.angle % 360) > 270 else 250
                angle_diff = (target_stall_angle - self.angle)
                self.angle += angle_diff * 0.03 
                lift_force *= 0.2
            
            lift_vec = pygame.Vector2(0, -lift_force)
            gravity_vec = pygame.Vector2(0, PHYSICS['GRAVITY'])
            drag_factor = PHYSICS['DRAG_COEFF']
            if self.is_stalling: drag_factor *= 1.5
            drag_vec = self.vel * -drag_factor

            # Consolidação de forças
            acceleration = thrust_vec + lift_vec + gravity_vec + drag_vec
            self.vel += acceleration
            
            # Limite de velocidade para jogabilidade
            if self.vel.length() > PHYSICS['MAX_THRUST'] + 1.2:
                self.vel.scale_to_length(PHYSICS['MAX_THRUST'] + 1.2)
            
            self.pos += self.vel

            # Limite de teto (nuvens)
            if self.pos.y < 20: 
                self.pos.y = 20
                self.vel.y = max(0, self.vel.y)

            # Lógica de Pouso ou Colisão com o Chão
            if self.pos.y >= GROUND_Y:
                if abs(self.vel.y) < 1.0 and abs(self.angle % 360) < 25:
                    # Pouso bem sucedido
                    self.is_on_ground = True
                    self.pos.y = GROUND_Y
                    self.vel.y = 0
                    self.angle = 0
                else:
                    # Queda fatal
                    self.alive = False

        # Wrap de Tela (Horizontal)
        if self.pos.x > SCREEN_WIDTH: self.pos.x = 0
        if self.pos.x < 0: self.pos.x = SCREEN_WIDTH

    def update(self):
        """Atualiza a física, áudio e representação visual do avião."""
        self.apply_physics()
        
        # Atualiza volume do motor baseado na aceleração
        if self.channel and self.alive:
            vol = 0.1 + (self.thrust / PHYSICS['MAX_THRUST']) * 0.5
            self.channel.set_volume(vol)
        elif self.channel:
            self.channel.stop()

        # Rotação da imagem
        display_angle = self.angle
        if self.is_stalling and self.alive:
            # Efeito de tremor durante o stall
            display_angle += math.sin(pygame.time.get_ticks() * 0.05) * 2
            
        self.image = pygame.transform.rotate(self.original_image, display_angle)
        self.rect = self.image.get_rect(center=self.pos)
        
        if self.fire_cooldown > 0:
            self.fire_cooldown -= 1

    def get_bullet_spawn(self):
        """Calcula a posição e velocidade para o disparo de um projétil."""
        rad = math.radians(self.angle)
        forward = pygame.Vector2(math.cos(rad), -math.sin(rad))
        
        if self.shoot_sound:
            self.shoot_sound.play()
            
        return self.pos + forward * 30, forward * COMBAT['BULLET_SPEED']
