"""
MODERN BIPLANES: WW1 EDITION
Módulo: generate_sound.py
Descrição: Script utilitário para gerar efeitos sonoros via código (ondas senoidais/ruído).
Autor: Renato Gritti
Data: 2026-04-12
"""

import wave
import struct
import math
import random
import os

def create_engine_sound(filename, duration=1.0, freq=120, sample_rate=44100):
    """Gera um som de motor em loop (híbrido Dente de Serra/Quadrada)."""
    n_samples = int(duration * sample_rate)
    # Garante que o diretório existe
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    
    with wave.open(filename, 'w') as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(sample_rate)
        
        for i in range(n_samples):
            t = i / sample_rate
            # Onda dente de serra para o "zumbido"
            val = 2.0 * (t * freq - math.floor(0.5 + t * freq))
            # Sub-harmônico para dar profundidade
            val += 0.5 * math.sin(2 * math.pi * (freq * 0.5) * t)
            # Ruído para aspereza
            val += random.uniform(-0.1, 0.1)
            
            val = max(-1, min(1, val))
            sample = int(val * 32767)
            f.writeframesraw(struct.pack('<h', sample))

def create_shot_sound(filename, duration=0.15, sample_rate=44100):
    """Gera um estalo de metralhadora (Ruído branco com decaimento)."""
    n_samples = int(duration * sample_rate)
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    
    with wave.open(filename, 'w') as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(sample_rate)
        
        for i in range(n_samples):
            # Decaimento de volume
            decay = (1.0 - i / n_samples)
            # Mistura ruído branco com um "pop" de baixa frequência
            pop = math.sin(2 * math.pi * 100 * (i/sample_rate)) * 0.5
            noise = random.uniform(-1, 1) * 0.5
            val = (pop + noise) * decay
            
            val = max(-1, min(1, val))
            sample = int(val * 32767)
            f.writeframesraw(struct.pack('<h', sample))

if __name__ == "__main__":
    # Caminhos relativos a partir da pasta src/
    image_dir = os.path.join("..", "assets", "sounds")
    
    motor_path = os.path.join(image_dir, "motor.wav")
    shoot_path = os.path.join(image_dir, "shoot.wav")
    
    create_engine_sound(motor_path)
    create_shot_sound(shoot_path)
    print(f"Sons criados com sucesso em: {image_dir}")
