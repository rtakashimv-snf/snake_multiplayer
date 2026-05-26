"""
World — lógica central do jogo.

Colisões PvP:
  1. Cabeça vs corpo alheio  → cobra atacante morre
  2. Head-on (cabeças)       → ambas morrem
  3. Auto-colisão            → cobra morre
  4. Parede                  → cobra morre
"""

from __future__ import annotations
import random
from typing import List, Optional
import pygame as pg
from config import *
from entities import Snake, Food, spawn_food
from input import InputState, UP, DOWN, LEFT, RIGHT, NONE


class World:
    def __init__(self):
        self.snakes: List[Snake] = []
        self.foods:  List[Food]  = []
        self._tick   = 0
        self._setup_snakes()
        self._spawn_food()

    # ── Setup ──────────────────────────────────────────────────────────────────
    def _setup_snakes(self):
        """Spawna cobras nos lados opostos viradas uma para a outra."""
        mid_r = ROWS // 2
        self.snakes = [
            Snake(0, (6,        mid_r), RIGHT),
            Snake(1, (COLS - 7, mid_r), LEFT),
        ]

    def _occupied(self) -> set:
        cells = set()
        for s in self.snakes:
            cells.update(s.body)
        for f in self.foods:
            cells.add(f.pos)
        return cells

    def _spawn_food(self):
        occ   = self._occupied()
        golden = random.random() < GOLDEN_CHANCE
        self.foods.append(spawn_food(occ, golden))

    # ── Update ─────────────────────────────────────────────────────────────────
    def update(self, states: List[InputState]) -> bool:
        """Avança um tick. Retorna True se o jogo ainda continua."""
        alive_before = [s for s in self.snakes if s.alive]
        if len(alive_before) < 2:
            return False

        # Aplica input
        for snake, state in zip(self.snakes, states):
            if snake.alive and state.direction != NONE:
                snake.queue_direction(state.direction)

        # Move todas as cobras vivas
        new_heads = {}
        for snake in alive_before:
            new_heads[snake.player_id] = snake.step()

        # ── Colisões ────────────────────────────────────────────────────────
        dead_ids = set()

        for snake in alive_before:
            hx, hy = snake.head

            # 1. Parede
            if not (0 <= hx < COLS and 0 <= hy < ROWS):
                dead_ids.add(snake.player_id)
                continue

            # 2. Auto-colisão (ignora os primeiros IGNORE_SELF_TAIL segmentos)
            if snake.head in set(snake.body[IGNORE_SELF_TAIL + 1:]):
                dead_ids.add(snake.player_id)
                continue

        # 3. PvP: cabeça vs corpo alheio / head-on
        if len(alive_before) == 2:
            s0, s1 = alive_before[0], alive_before[1]
            h0, h1 = s0.head, s1.head

            # Head-on
            if h0 == h1:
                dead_ids.add(s0.player_id)
                dead_ids.add(s1.player_id)
            else:
                # Cabeça de s0 no corpo de s1 (excluindo cabeça de s1 — tratada acima)
                if h0 in set(s1.body[1:]):
                    dead_ids.add(s0.player_id)
                # Cabeça de s1 no corpo de s0
                if h1 in set(s0.body[1:]):
                    dead_ids.add(s1.player_id)

        # Aplica mortes
        for snake in alive_before:
            if snake.player_id in dead_ids:
                snake.die()

        # ── Comida ──────────────────────────────────────────────────────────
        for snake in self.snakes:
            if not snake.alive:
                continue
            eaten = [f for f in self.foods if f.pos == snake.head]
            for food in eaten:
                snake.score += food.pts
                snake.grow(food.grow)
                self.foods.remove(food)
                self._spawn_food()

        self._tick += 1

        # Garante no mínimo 1 comida
        if not self.foods:
            self._spawn_food()

        alive_now = [s for s in self.snakes if s.alive]
        return len(alive_now) >= 2

    # ── Estado do jogo ─────────────────────────────────────────────────────────
    @property
    def game_over(self) -> bool:
        return sum(1 for s in self.snakes if s.alive) < 2

    def winner(self) -> Optional[Snake]:
        alive = [s for s in self.snakes if s.alive]
        if len(alive) == 1:
            return alive[0]
        if len(alive) == 0:
            # Desempate por pontuação
            return max(self.snakes, key=lambda s: s.score) if \
                   self.snakes[0].score != self.snakes[1].score else None
        return None

    # ── Desenho ────────────────────────────────────────────────────────────────
    def draw(self, surf: pg.Surface):
        # Rastro das cobras mortas
        for snake in self.snakes:
            if not snake.alive:
                snake.draw_trail(surf)

        # Comida
        for food in self.foods:
            food.draw(surf)

        # Cobras vivas
        for snake in self.snakes:
            if snake.alive:
                snake.draw(surf, self._tick)
