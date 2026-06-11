"""
MODERN BIPLANES: WW1 EDITION
Módulo: game.py
Descrição: Motor principal do jogo, gerenciamento de estados, colisões e renderização.
Autor: Renato Gritti
Data: 2026-04-12
"""

import pygame
import random
import math
from src.constants import *
from config import IMG_PATHS, SND_PATHS, PHYSICS, COMBAT, BALLOON, UI
from src.plane import Plane
from src.bullet import Bullet
from src.balloon import Balloon
from src.utils import clean_transparency

class Particle(pygame.sprite.Sprite):
    """Representa uma partícula de explosão com física simples e tempo de vida."""
    def __init__(self, pos, color):
        super().__init__()
        size = random.randint(3, 7)
        self.image = pygame.Surface((size, size))
        self.image.fill(color)
        self.rect = self.image.get_rect(center=pos)
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2(random.uniform(-3, 3), random.uniform(-3, 3))
        self.lifetime = random.randint(20, 50)

    def update(self):
        """Atualiza a posição e reduz o tempo de vida da partícula."""
        self.pos += self.vel
        self.vel.y += 0.05 # Gravidade nas partículas
        self.rect.center = self.pos
        self.lifetime -= 1
        if self.lifetime <= 0:
            self.kill()

class Cloud(pygame.sprite.Sprite):
    """Representa nuvens em diferentes camadas de profundidade (parallax)."""
    def __init__(self, image, layer):
        super().__init__()
        self.layer = layer # 0 = fundo médio, 1 = frente, 2 = fundo distante (estático)
        
        if layer == 2:
            scale = random.uniform(0.1, 0.25)
            self.image = pygame.transform.scale(image, (int(512 * scale), int(256 * scale)))
            self.image.set_alpha(100) 
            self.speed = 0 
        else:
            scale = random.uniform(0.3, 0.8)
            self.image = pygame.transform.scale(image, (int(512 * scale), int(256 * scale)))
            if layer == 0: self.image.set_alpha(180)
            self.speed = random.uniform(0.2, 1.0) * (0.5 if layer == 0 else 1.2)
        
        self.pos = pygame.Vector2(random.uniform(-200, SCREEN_WIDTH), random.uniform(50, 400))
        self.rect = self.image.get_rect(center=self.pos)

    def update(self):
        """Atualiza a posição horizontal da nuvem para o efeito de movimento."""
        if self.speed == 0: return
        self.pos.x += self.speed
        if self.pos.x > SCREEN_WIDTH + 300:
            self.pos.x = -300
            self.pos.y = random.uniform(50, 400)
        self.rect.center = self.pos

class Game:
    """
    Classe principal controladora do jogo.
    Gerencia o loop de atualização, desenho, sons e fluxo de estados.
    """
    def __init__(self, screen):
        """Inicializa o motor do jogo e carrega recursos básicos."""
        self.screen = screen
        self.state = MENU
        
        # Criação do Degradê do Céu Procedural
        self.sky_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        c_top = (100, 180, 255) 
        c_mid = (135, 206, 235) 
        for y in range(SCREEN_HEIGHT):
            ratio = y / SCREEN_HEIGHT
            r = int(c_top[0] * (1 - ratio) + c_mid[0] * ratio)
            g = int(c_top[1] * (1 - ratio) + c_mid[1] * ratio)
            b = int(c_top[2] * (1 - ratio) + c_mid[2] * ratio)
            pygame.draw.line(self.sky_surface, (r, g, b), (0, y), (SCREEN_WIDTH, y))

        # Carregamento de Cenário (Caminhos centralizados no config.py)
        mnt_img = pygame.image.load(IMG_PATHS['mountains']).convert()
        mnt_img.set_colorkey(WHITE)
        mnt_img = clean_transparency(mnt_img, WHITE, threshold=240)
        self.mountains = pygame.transform.scale(mnt_img, (SCREEN_WIDTH, 200))
        self.mountains_rect = self.mountains.get_rect(bottom=GROUND_Y + 45)

        tower_img = pygame.image.load(IMG_PATHS['tower']).convert()
        tower_img.set_colorkey(WHITE)
        tower_img = clean_transparency(tower_img, WHITE)
        self.tower = pygame.transform.scale(tower_img, (80, 120))
        self.tower_rect = self.tower.get_rect(midbottom=(SCREEN_WIDTH // 2, GROUND_Y + 20))

        cloud_raw = pygame.image.load(IMG_PATHS['cloud']).convert()
        self.cloud_base = clean_transparency(cloud_raw, (255, 0, 255), threshold=50)

        # Grupos de Sprites (Layers)
        self.planes = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        self.balloons = pygame.sprite.Group()
        self.particles = pygame.sprite.Group()
        self.distant_clouds = pygame.sprite.Group() 
        self.back_clouds = pygame.sprite.Group()    
        self.front_clouds = pygame.sprite.Group()   

        for _ in range(5): self.distant_clouds.add(Cloud(self.cloud_base, 2))
        for _ in range(3): self.back_clouds.add(Cloud(self.cloud_base, 0))
        for _ in range(2): self.front_clouds.add(Cloud(self.cloud_base, 1))

        # Configuração de Áudio (Usando SND_PATHS do config.py)
        pygame.mixer.set_num_channels(32)
        pygame.mixer.set_reserved(4) 
        try:
            self.motor_sound = pygame.mixer.Sound(SND_PATHS['motor'])
            self.shoot_sound = pygame.mixer.Sound(SND_PATHS['shoot'])
            self.shoot_sound.set_volume(0.8)
        except:
            self.motor_sound = None
            self.shoot_sound = None

        self.p1 = None
        self.p2 = None
        self.score = [0, 0] 
        self.balloon_timer = 0
        self.font = pygame.font.SysFont("Arial", 24, bold=True)
        self.large_font = pygame.font.SysFont("Arial", 48, bold=True)

    def start_game(self, mode):
        """Inicia uma nova partida configurando os aviões e limpando o campo."""
        self.state = mode
        pygame.mixer.stop()
        
        self.planes.empty()
        self.bullets.empty()
        self.balloons.empty()
        self.particles.empty()
        self.score = [0, 0]
        self.balloon_timer = 0
        
        p1_ctrl = {'pitch_up': pygame.K_UP, 'pitch_down': pygame.K_DOWN, 
                   'accel': pygame.K_RIGHT, 'decel': pygame.K_LEFT, 'fire': pygame.K_RCTRL}
        self.p1 = Plane(100, GROUND_Y, IMG_PATHS['plane_red'], RED, p1_ctrl, self.motor_sound, self.shoot_sound)
        self.planes.add(self.p1)
        
        if mode == PLAYING_2P:
            p2_ctrl = {'pitch_up': pygame.K_w, 'pitch_down': pygame.K_s, 
                       'accel': pygame.K_d, 'decel': pygame.K_a, 'fire': pygame.K_SPACE}
            self.p2 = Plane(SCREEN_WIDTH - 100, GROUND_Y, IMG_PATHS['plane_blue'], BLUE, p2_ctrl, self.motor_sound, self.shoot_sound)
            self.p2.original_image = pygame.transform.flip(self.p2.original_image, True, False)
            self.p2.angle = 180
            self.planes.add(self.p2)
        elif mode == PLAYING_1P:
            self.p2 = Plane(SCREEN_WIDTH - 100, GROUND_Y, IMG_PATHS['plane_blue'], BLUE, None, self.motor_sound, self.shoot_sound)
            self.p2.original_image = pygame.transform.flip(self.p2.original_image, True, False)
            self.p2.angle = 180
            self.planes.add(self.p2)
        else:
            self.p2 = None

    def explode(self, pos, color):
        """Cria um efeito visual de explosão na posição especificada."""
        for _ in range(20):
            self.particles.add(Particle(pos, color))
        for _ in range(10):
            self.particles.add(Particle(pos, (255, 165, 0)))

    def handle_ai(self):
        """Lógica simples de perseguição para o avião controlado pelo computador."""
        if self.state == PLAYING_1P and self.p2 and self.p2.alive:
            if self.p2.is_on_ground:
                self.p2.thrust = min(self.p2.thrust + PHYSICS['THRUST_ACCEL'], PHYSICS['MAX_THRUST'])
                if self.p2.vel.length() > PHYSICS['TAKEOFF_SPEED']:
                    self.p2.angle = min(self.p2.angle + 1, 15)
            else:
                target_pos = self.p1.pos
                diff = target_pos - self.p2.pos
                target_angle = math.degrees(math.atan2(-diff.y, diff.x))
                angle_diff = (target_angle - self.p2.angle + 180) % 360 - 180
                
                if abs(angle_diff) > 5:
                    if angle_diff > 0: self.p2.angle += 1.5
                    else: self.p2.angle -= 1.5
                
                if self.p2.vel.length() < 2: 
                    self.p2.thrust = min(self.p2.thrust + PHYSICS['THRUST_ACCEL'], PHYSICS['MAX_THRUST'])
                elif self.p2.vel.length() > 3:
                    self.p2.thrust = max(self.p2.thrust - PHYSICS['THRUST_ACCEL'], 0.5)
                    
                if abs(angle_diff) < 20 and random.random() < 0.03:
                    self.shoot(self.p2)

    def shoot(self, plane):
        """Gerencia o disparo de projéteis com controle de cadência."""
        if plane.fire_cooldown <= 0 and plane.alive:
            pos, vel = plane.get_bullet_spawn()
            bullet = Bullet(pos, vel, plane.color)
            self.bullets.add(bullet)
            plane.fire_cooldown = COMBAT['FIRE_RATE']

    def update(self):
        """Atualiza toda a lógica do jogo: movimento, IA e colisões."""
        if self.state in [PLAYING_1P, PLAYING_2P, PLAYING_TEST]:
            keys = pygame.key.get_pressed()
            
            self.back_clouds.update()
            self.front_clouds.update()

            # Lógica de spawn do balão (Sincronizada com BALLOON['SPAWN_RATE'])
            self.balloon_timer += 1
            if self.balloon_timer >= BALLOON['SPAWN_RATE']:
                self.balloon_timer = 0
                self.balloons.add(Balloon())

            self.p1.handle_input(keys)
            if keys[self.p1.controls['fire']]: self.shoot(self.p1)
            
            if self.state == PLAYING_2P:
                self.p2.handle_input(keys)
                if keys[self.p2.controls['fire']]: self.shoot(self.p2)
            elif self.state == PLAYING_1P:
                self.handle_ai()
                
            self.planes.update()
            self.bullets.update()
            self.balloons.update()
            self.particles.update()
            
            # 1. Colisão Projetil vs Avião
            for bullet in self.bullets:
                if self.p1.alive and self.p1.rect.collidepoint(bullet.pos):
                    if bullet.owner_color != self.p1.color:
                        self.p1.alive = False
                        self.score[1] += 1
                        bullet.kill()
                        self.explode(self.p1.pos, self.p1.color)
                
                if self.p2 and self.p2.alive and self.p2.rect.collidepoint(bullet.pos):
                    if bullet.owner_color != self.p2.color:
                        self.p2.alive = False
                        self.score[0] += 1
                        bullet.kill()
                        self.explode(self.p2.pos, self.p2.color)
            
            # 2. Colisão Projetil vs Balão
            for bullet in self.bullets:
                for balloon in self.balloons:
                    if balloon.rect.collidepoint(bullet.pos):
                        if bullet.owner_color == RED: self.score[0] += 1
                        else: self.score[1] += 1
                        bullet.kill()
                        self.explode(balloon.pos, (255, 255, 255))
                        balloon.kill()

            # 3. Colisão Avião vs Cenário (Torre/Chão)
            for p in self.planes:
                if p.alive:
                    if p.rect.colliderect(self.tower_rect):
                        p.alive = False
                        self.explode(p.pos, p.color)
                        if p == self.p1: self.score[1] += 1
                        else: self.score[0] += 1
                    elif not p.alive: # Crash detectado pela física interna
                        if p == self.p1: self.score[1] += 1
                        else: self.score[0] += 1
                        self.explode(p.pos, p.color)

            # Verificação de Vencedor
            if self.score[0] >= COMBAT['WIN_SCORE'] or self.score[1] >= COMBAT['WIN_SCORE']:
                self.state = GAME_OVER
            
            # Respawn automático enquanto não houver vencedor
            if self.state != GAME_OVER:
                if not self.p1.alive:
                    self.respawn_plane(self.p1)
                if self.p2 and not self.p2.alive:
                    self.respawn_plane(self.p2)

    def respawn_plane(self, plane):
        """Reinicializa um avião após sua destruição."""
        if plane == self.p1:
            plane.pos = pygame.Vector2(100, GROUND_Y)
            plane.angle = 0
        else:
            plane.pos = pygame.Vector2(SCREEN_WIDTH - 100, GROUND_Y)
            plane.angle = 180
        
        plane.vel = pygame.Vector2(0, 0)
        plane.thrust = 0
        plane.is_on_ground = True
        plane.alive = True
        if hasattr(plane, 'exploded'): del plane.exploded
        if plane.channel:
            plane.channel.play(plane.motor_sound, loops=-1)

    def draw_runway(self):
        """Desenha a grama e a pista de pouso."""
        pygame.draw.rect(self.screen, (34, 139, 34), (0, GROUND_Y + 10, SCREEN_WIDTH, SCREEN_HEIGHT - GROUND_Y)) 
        pygame.draw.rect(self.screen, (101, 67, 33), (0, GROUND_Y + 20, SCREEN_WIDTH, 40)) 
        for x in range(0, SCREEN_WIDTH, 50):
            pygame.draw.line(self.screen, (80, 50, 20), (x, GROUND_Y + 20), (x + 10, GROUND_Y + 60), 2)

    def draw_horizon_gradient(self):
        """Desenha um degradê suave entre as montanhas e o solo."""
        start_y = GROUND_Y - 40
        end_y = GROUND_Y + 10
        height = end_y - start_y
        c1, c2 = (40, 60, 80), (34, 139, 34)
        for i in range(height):
            ratio = i / height
            r = int(c1[0] * (1 - ratio) + c2[0] * ratio)
            g = int(c1[1] * (1 - ratio) + c2[1] * ratio)
            b = int(c1[2] * (1 - ratio) + c2[2] * ratio)
            pygame.draw.line(self.screen, (r, g, b), (0, start_y + i), (SCREEN_WIDTH, start_y + i))

    def draw(self):
        """Renderiza todas as camadas do jogo em ordem de profundidade Z."""
        self.screen.blit(self.sky_surface, (0, 0)) # Camada 0: Céu
        self.distant_clouds.draw(self.screen)      # Camada 1: Nuvens Distantes
        self.screen.blit(self.mountains, self.mountains_rect) # Camada 2: Montanhas
        self.draw_horizon_gradient()               # Camada 3: Horizonte
        self.back_clouds.draw(self.screen)         # Camada 4: Nuvens Médias
        self.draw_runway()
        
        if self.state == MENU:
            self.draw_menu()
        elif self.state in [PLAYING_1P, PLAYING_2P, PLAYING_TEST, GAME_OVER]:
            self.screen.blit(self.tower, self.tower_rect)
            self.balloons.draw(self.screen)
            self.bullets.draw(self.screen)
            self.particles.draw(self.screen)
            self.planes.draw(self.screen)
            self.front_clouds.draw(self.screen)    # Camada 5: Nuvens Frontais
            self.draw_scores()
            if self.state == GAME_OVER:
                self.draw_game_over()

    def draw_menu(self):
        """Renderiza a tela de menu inicial."""
        title = self.large_font.render("MODERN BIPLANES: WW1 EDITION", True, WHITE)
        p1_btn = self.font.render("Pressione '1' para 1 JOGADOR (vs IA)", True, RED)
        p2_btn = self.font.render("Pressione '2' para 2 JOGADORES (Local)", True, BLUE)
        test_btn = self.font.render("Pressione '3' para VOO DE TESTE (Solo)", True, HEALTH_GREEN)
        self.screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 200))
        self.screen.blit(p1_btn, (SCREEN_WIDTH//2 - p1_btn.get_width()//2, 350))
        self.screen.blit(p2_btn, (SCREEN_WIDTH//2 - p2_btn.get_width()//2, 400))
        self.screen.blit(test_btn, (SCREEN_WIDTH//2 - test_btn.get_width()//2, 450))

    def draw_scores(self):
        """Renderiza os contadores de pontuação de forma visível e estilizada."""
        p1_txt = self.large_font.render(str(self.score[0]), True, RED)
        p2_txt = self.large_font.render(str(self.score[1]), True, BLUE)
        
        # Placar P1 (Esquerda)
        s1 = pygame.Surface((UI['SCORE_CIRCLE_RADIUS'] * 2, UI['SCORE_CIRCLE_RADIUS'] * 2), pygame.SRCALPHA)
        pygame.draw.circle(s1, (0, 0, 0, UI['OVERLAY_ALPHA']), (UI['SCORE_CIRCLE_RADIUS'], UI['SCORE_CIRCLE_RADIUS']), UI['SCORE_CIRCLE_RADIUS'])
        self.screen.blit(s1, (UI['SCORE_MARGIN'], UI['SCORE_MARGIN']))
        self.screen.blit(p1_txt, (UI['SCORE_MARGIN'] + UI['SCORE_CIRCLE_RADIUS'] - p1_txt.get_width()//2, UI['SCORE_MARGIN'] + UI['SCORE_CIRCLE_RADIUS'] - p1_txt.get_height()//2))
        
        # Placar P2 (Direita)
        s2 = pygame.Surface((UI['SCORE_CIRCLE_RADIUS'] * 2, UI['SCORE_CIRCLE_RADIUS'] * 2), pygame.SRCALPHA)
        pygame.draw.circle(s2, (0, 0, 0, UI['OVERLAY_ALPHA']), (UI['SCORE_CIRCLE_RADIUS'], UI['SCORE_CIRCLE_RADIUS']), UI['SCORE_CIRCLE_RADIUS'])
        self.screen.blit(s2, (SCREEN_WIDTH - UI['SCORE_MARGIN'] - UI['SCORE_CIRCLE_RADIUS']*2, UI['SCORE_MARGIN']))
        self.screen.blit(p2_txt, (SCREEN_WIDTH - UI['SCORE_MARGIN'] - UI['SCORE_CIRCLE_RADIUS'] - p2_txt.get_width()//2, UI['SCORE_MARGIN'] + UI['SCORE_CIRCLE_RADIUS'] - p2_txt.get_height()//2))

        # Indicador de Meta
        goal_txt = self.font.render(f"META: {COMBAT['WIN_SCORE']}", True, WHITE)
        self.screen.blit(goal_txt, (SCREEN_WIDTH//2 - goal_txt.get_width()//2, UI['SCORE_MARGIN']))

    def draw_game_over(self):
        """Renderiza a mensagem de fim de jogo e o campeão."""
        if self.score[0] >= COMBAT['WIN_SCORE']:
            msg, color = "JOGADOR 1 É O ÁS!", RED
        elif self.score[1] >= COMBAT['WIN_SCORE']:
            msg, color = "JOGADOR 2 É O ÁS!", BLUE
        else:
            msg, color = "FIM DE JOGO!", WHITE
        
        text = self.large_font.render(msg, True, color)
        retry = self.font.render("Pressione 'R' para REINICIAR ou 'M' para MENU", True, GRAY)
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, UI['OVERLAY_ALPHA']))
        self.screen.blit(overlay, (0, 0))
        self.screen.blit(text, (SCREEN_WIDTH//2 - text.get_width()//2, SCREEN_HEIGHT//2 - 50))
        self.screen.blit(retry, (SCREEN_WIDTH//2 - retry.get_width()//2, SCREEN_HEIGHT//2 + 50))
