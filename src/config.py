"""Configurações globais do Snake Multiplayer."""

# ── Tela / grid ────────────────────────────────────────────────────────────────
CELL   = 22          # px por célula
COLS   = 44          # colunas
ROWS   = 34          # linhas
HUD_H  = 52          # altura do HUD no topo (px)
W      = COLS * CELL
H      = ROWS * CELL + HUD_H

FPS    = 10          # velocidade base

# ── Cores — tema retrô preto e branco ─────────────────────────────────────────
BG        = (0,   0,   0)    # preto puro
GRID_COL  = (28,  28,  28)   # grid quase invisível

# Jogadores
# P1 branco sólido, P2 cinza médio — distinguíveis mas monocromáticos
PLAYERS = [
    # (head, body, trail)
    ((255, 255, 255), (160, 160, 160), (60, 60, 60)),   # P1 branco
    ((180, 180, 180), ( 90,  90,  90), (35, 35, 35)),   # P2 cinza
]

FOOD_COLORS = [
    (255, 255, 255),   # comida normal — branco
    (200, 200, 200),   # comida dourada — cinza claro (diferenciado pelo anel)
]

TEXT_COL  = (255, 255, 255)
DIM_COL   = (100, 100, 100)
DEAD_COL  = ( 80,  80,  80)
WIN_COL   = (255, 255, 255)

# ── Comida ─────────────────────────────────────────────────────────────────────
FOOD_NORMAL_GROW   = 3    # segmentos que cresce ao comer comida normal
FOOD_GOLDEN_GROW   = 5    # segmentos que cresce ao comer comida dourada
FOOD_NORMAL_PTS    = 1
FOOD_GOLDEN_PTS    = 3
GOLDEN_CHANCE      = 0.15  # probabilidade de spawnar comida dourada

# ── Slither: rastro ────────────────────────────────────────────────────────────
TRAIL_MAX   = 6     # máximo de células de rastro visual que ficam após morte
TRAIL_ALPHA = 80    # transparência do rastro (0-255)

# ── PvP ────────────────────────────────────────────────────────────────────────
# Regra: se a CABEÇA de uma cobra encostar em QUALQUER parte do CORPO (ou
# cabeça) da outra, a que encostou morre. Cobra pode colidir com o próprio
# corpo (morte por auto-colisão) exceto os IGNORE_SELF_TAIL primeiros frames
# de crescimento (para evitar bug de spawn).
IGNORE_SELF_TAIL = 3

# ── Menu ───────────────────────────────────────────────────────────────────────
MENU_BLINK_MS = 500
