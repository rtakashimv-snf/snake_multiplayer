"""
Entidades do jogo: Snake e Food.
"""

from __future__ import annotations
import pygame as pg
import random
import math
from typing import List, Tuple, Set
from config import *
from input import UP, DOWN, LEFT, RIGHT, NONE

OPPOSITE = {UP: DOWN, DOWN: UP, LEFT: RIGHT, RIGHT: LEFT}


# ── Cobra ──────────────────────────────────────────────────────────────────────
class Snake:
    def __init__(self, player_id: int, start_pos: Tuple[int,int], direction: Tuple[int,int]):
        self.player_id  = player_id
        self.direction  = direction
        self._next_dir  = None
        self.alive      = True
        self.score      = 0

        cx, cy = start_pos
        dx, dy = direction
        self.body: List[Tuple[int,int]] = [
            (cx - dx*i, cy - dy*i) for i in range(6)
        ]

        self._grow_pending = 0
        self.trail: List[Tuple[int,int]] = []

        head_c, body_c, trail_c = PLAYERS[player_id % len(PLAYERS)]
        self.color_head  = head_c   # usado nos olhos e cabeça
        self.color_body  = body_c   # cor do corpo inteiro (uniforme)
        self.color_trail = trail_c

    def queue_direction(self, new_dir: Tuple[int,int]):
        if new_dir != NONE and new_dir != OPPOSITE.get(self.direction):
            self._next_dir = new_dir

    def step(self) -> Tuple[int,int]:
        if self._next_dir:
            self.direction = self._next_dir
            self._next_dir = None

        hx, hy   = self.body[0]
        dx, dy   = self.direction
        new_head = (hx + dx, hy + dy)
        self.body.insert(0, new_head)

        if self._grow_pending > 0:
            self._grow_pending -= 1
        else:
            self.body.pop()

        return new_head

    def grow(self, amount: int):
        self._grow_pending += amount

    def die(self):
        self.alive = False
        self.trail = list(self.body[:TRAIL_MAX])

    @property
    def head(self) -> Tuple[int,int]:
        return self.body[0]

    def body_set(self, skip_head=False) -> Set[Tuple[int,int]]:
        return set(self.body[1:] if skip_head else self.body)

    # ── Desenho ────────────────────────────────────────────────────────────────
    def draw(self, surf: pg.Surface, tick: int):
        if not self.body:
            return

        body_set = set(self.body)
        color    = self.color_body
        R        = CELL // 2   # raio de arredondamento das pontas

        for i, (cx, cy) in enumerate(self.body):
            x = cx * CELL
            y = cy * CELL + HUD_H

            # Vizinhos presentes no corpo
            has_up    = (cx,     cy - 1) in body_set
            has_down  = (cx,     cy + 1) in body_set
            has_left  = (cx - 1, cy    ) in body_set
            has_right = (cx + 1, cy    ) in body_set

            # Raio de cada canto: arredonda só onde NÃO há vizinho em AMBAS direções
            r_tl = R if (not has_up    and not has_left)  else 0
            r_tr = R if (not has_up    and not has_right) else 0
            r_bl = R if (not has_down  and not has_left)  else 0
            r_br = R if (not has_down  and not has_right) else 0

            _draw_rounded_cell(surf, color, x, y, CELL, CELL,
                               r_tl, r_tr, r_bl, r_br)

        # Olhos por cima, na cabeça
        self._draw_eyes(surf, tick)

    def _draw_eyes(self, surf: pg.Surface, tick: int):
        cx, cy = self.head
        dx, dy = self.direction
        px = cx * CELL + CELL // 2
        py = cy * CELL + HUD_H + CELL // 2

        eye_r    = max(2, CELL // 7)
        eye_dist = CELL // 4
        perp     = (-dy, dx)
        for sign in (+1, -1):
            ex = int(px + perp[0] * eye_dist * sign + dx * eye_dist)
            ey = int(py + perp[1] * eye_dist * sign + dy * eye_dist)
            pg.draw.circle(surf, (0, 0, 0), (ex, ey), eye_r)
            blink_open = (tick // FPS) % 4 != 0   # pisca 1 frame a cada 4s
            if blink_open:
                pg.draw.circle(surf, self.color_head, (ex, ey), eye_r - 1)

    def draw_trail(self, surf: pg.Surface):
        for i, (cx, cy) in enumerate(self.trail):
            alpha = int(TRAIL_ALPHA * (1 - i / max(len(self.trail), 1)))
            s = pg.Surface((CELL, CELL), pg.SRCALPHA)
            s.fill(self.color_trail + (alpha,))
            surf.blit(s, (cx * CELL, cy * CELL + HUD_H))


# ── Comida ─────────────────────────────────────────────────────────────────────
class Food:
    def __init__(self, pos: Tuple[int,int], golden: bool = False):
        self.pos    = pos
        self.golden = golden
        self.pts    = FOOD_GOLDEN_PTS  if golden else FOOD_NORMAL_PTS
        self.grow   = FOOD_GOLDEN_GROW if golden else FOOD_NORMAL_GROW
        self._born  = pg.time.get_ticks()

    def draw(self, surf: pg.Surface):
        cx, cy = self.pos
        age    = (pg.time.get_ticks() - self._born) / 1000
        pulse  = 0.5 + 0.5 * math.sin(age * 4)
        r      = int((CELL // 2 - 3) + pulse * 2)

        px = cx * CELL + CELL // 2
        py = cy * CELL + HUD_H + CELL // 2

        if self.golden:
            size = r + 3
            pts  = [(px, py - size), (px + size, py),
                    (px, py + size), (px - size, py)]
            pg.draw.polygon(surf, (255, 255, 255), pts)
            pg.draw.polygon(surf, (0, 0, 0), pts, 2)
            pg.draw.line(surf, (0, 0, 0), (px - r//2, py), (px + r//2, py), 1)
            pg.draw.line(surf, (0, 0, 0), (px, py - r//2), (px, py + r//2), 1)
        else:
            s    = r * 2
            rect = pg.Rect(px - r, py - r, s, s)
            pg.draw.rect(surf, (255, 255, 255), rect, border_radius=2)
            pg.draw.rect(surf, (0, 0, 0), rect, 1, border_radius=2)


# ── Helpers ────────────────────────────────────────────────────────────────────
def _draw_rounded_cell(surf, color, x, y, w, h, r_tl, r_tr, r_bl, r_br):
    """
    Rect de célula inteira com cantos arredondados independentes.
    Estratégia: rect central + 4 rects de borda + círculos nos cantos externos.
    Garante preenchimento completo sem buracos.
    """
    # Corpo central (sempre preenchido)
    pg.draw.rect(surf, color, (x, y, w, h))

    # Apaga os cantos que precisam ser arredondados desenhando BG neles
    # e depois redesenha o círculo
    bg = BG
    if r_tl:
        pg.draw.rect(surf, bg, (x, y, r_tl, r_tl))
        pg.draw.circle(surf, color, (x + r_tl, y + r_tl), r_tl)
    if r_tr:
        pg.draw.rect(surf, bg, (x + w - r_tr, y, r_tr, r_tr))
        pg.draw.circle(surf, color, (x + w - r_tr, y + r_tr), r_tr)
    if r_bl:
        pg.draw.rect(surf, bg, (x, y + h - r_bl, r_bl, r_bl))
        pg.draw.circle(surf, color, (x + r_bl, y + h - r_bl), r_bl)
    if r_br:
        pg.draw.rect(surf, bg, (x + w - r_br, y + h - r_br, r_br, r_br))
        pg.draw.circle(surf, color, (x + w - r_br, y + h - r_br), r_br)


def _lerp_color(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def spawn_food(occupied: set, golden: bool = False) -> Food:
    attempts = 0
    while attempts < 500:
        pos = (random.randint(0, COLS - 1), random.randint(0, ROWS - 1))
        if pos not in occupied:
            return Food(pos, golden)
        attempts += 1
    for col in range(COLS):
        for row in range(ROWS):
            if (col, row) not in occupied:
                return Food((col, row), golden)
    return Food((COLS // 2, ROWS // 2), golden)
