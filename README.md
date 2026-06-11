# Modern Biplanes: WW1 Edition

Um jogo de combate aéreo inspirado no clássico *Biplanes*, desenvolvido em Python com Pygame. Esta edição apresenta físicas de voo aprimoradas, sistema de *stall* realista e cenários com profundidade 3D.

## 🚀 Como Jogar

### Pré-requisitos
- Python 3.10 ou superior
- Pygame-ce (ou Pygame 2.5+)

### Instalação
1. Clone este repositório ou baixe os arquivos.
2. Crie um ambiente virtual (opcional, mas recomendado):
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Linux/Mac
   .\.venv\Scripts\activate   # Windows
   ```
3. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

### Execução
Inicie o jogo rodando o arquivo principal na raiz do projeto:
```bash
python main.py
```

## 🎮 Controles

### Jogador 1 (Avião Vermelho)
- **Setas Cima/Baixo**: Inclinação (Pitch)
- **Setas Esquerda/Direita**: Acelerar / Desacelerar
- **Ctrl Direito**: Disparar metralhadora

### Jogador 2 (Avião Azul)
- **W / S**: Inclinação (Pitch)
- **A / D**: Acelerar / Desacelerar
- **Espaço**: Disparar metralhadora

## 🛠️ Modos de Jogo
1. **1 PLAYER**: Enfrente uma IA que persegue e tenta te abater.
2. **2 PLAYERS**: Combate local em tela dividida (mesmo teclado).
3. **VOO DE TESTE**: Voe sozinho para praticar manobras e abater os balões livres.

## ⚙️ Mecânicas de Voo
- **Stall**: Se a velocidade cair demais, o avião perde sustentação e o nariz cai. Mergulhe para ganhar velocidade e recuperar o controle!
- **Combate**: Um único tiro ou colisão destrói o avião. O primeiro a atingir 15 pontos vence.

---
Desenvolvido por Renato Gritti.
