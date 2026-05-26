"""
HUD — placar, overlays de menu e fim de jogo.
"""

from __future__ import annotations
import pygame as pg
from config import *
from typing import Optional, TYPE_CHECKING
if TYPE_CHECKING:
    from world import World
    from input import InputManager


def _lerp_color(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


class HUD:
    def __init__(self):
        pg.font.init()
        self._font_big   = pg.font.SysFont("monospace", 46, bold=True)
        self._font_mid   = pg.font.SysFont("monospace", 28, bold=True)
        self._font_small = pg.font.SysFont("monospace", 18)
        self._font_tiny  = pg.font.SysFont("monospace", 14)

    # ── Grid de fundo ──────────────────────────────────────────────────────────
    def draw_grid(self, surf: pg.Surface):
        for x in range(0, W, CELL):
            pg.draw.line(surf, GRID_COL, (x, HUD_H), (x, H))
        for y in range(HUD_H, H, CELL):
            pg.draw.line(surf, GRID_COL, (0, y), (W, y))

    # ── HUD superior ───────────────────────────────────────────────────────────
    def draw_hud(self, surf: pg.Surface, world: "World", input_mgr: "InputManager"):
        # Fundo do HUD
        pg.draw.rect(surf, (10, 10, 10), (0, 0, W, HUD_H))
        pg.draw.line(surf, GRID_COL, (0, HUD_H - 1), (W, HUD_H - 1), 2)

        for i, snake in enumerate(world.snakes):
            head_c = PLAYERS[i][0]
            color  = head_c if snake.alive else DEAD_COL
            label  = input_mgr.source_label(i)

            # Painel do jogador
            pad = 14
            side_w = W // 2

            if i == 0:
                x_base = pad
                align  = "left"
            else:
                x_base = W - pad
                align  = "right"

            # Nome + device
            name_surf  = self._font_mid.render(f"P{i+1}", True, color)
            label_surf = self._font_tiny.render(label, True, DIM_COL)
            score_surf = self._font_big.render(str(snake.score), True, color)

            if align == "left":
                surf.blit(name_surf,  (x_base, 4))
                surf.blit(label_surf, (x_base, 30))
                surf.blit(score_surf, (x_base + name_surf.get_width() + 12, 2))
            else:
                surf.blit(score_surf, (x_base - score_surf.get_width(), 2))
                surf.blit(name_surf,  (x_base - name_surf.get_width(), 4))
                surf.blit(label_surf, (x_base - label_surf.get_width(), 30))

            # Barra de comprimento (slither-like feedback visual)
            bar_w = side_w - 100
            bar_h = 5
            length_ratio = min(len(snake.body) / 60.0, 1.0)
            bar_x = pad if i == 0 else (W // 2 + 50)
            bar_y = HUD_H - bar_h - 4
            pg.draw.rect(surf, (30, 30, 30), (bar_x, bar_y, bar_w, bar_h), border_radius=2)
            pg.draw.rect(surf, color, (bar_x, bar_y, int(bar_w * length_ratio), bar_h), border_radius=2)

        # Divisória central
        pg.draw.line(surf, GRID_COL, (W // 2, 4), (W // 2, HUD_H - 8), 1)

    # ── Overlay semitransparente ────────────────────────────────────────────────
    def _overlay(self, surf: pg.Surface, alpha: int = 160):
        s = pg.Surface((W, H), pg.SRCALPHA)
        s.fill((0, 0, 0, alpha))
        surf.blit(s, (0, 0))

    # ── Tela de menu / início ─────────────────────────────────────────────────
    def draw_start_screen(self, surf: pg.Surface, input_mgr: "InputManager", tick: int):
        self._overlay(surf, 200)

        title  = self._font_big.render("SNAKE  ×2", True, WIN_COL)
        surf.blit(title, (W // 2 - title.get_width() // 2, H // 2 - 100))

        # Controles
        lines = [
            f"P1 [{input_mgr.source_label(0)}]  →  verde",
            f"P2 [{input_mgr.source_label(1)}]  →  azul",
            "",
            "Cabeça no corpo alheio = adversário morre",
            "Losango ◆ vale 3 pts e cresce mais",
            "",
        ]
        for i, line in enumerate(lines):
            s = self._font_small.render(line, True, TEXT_COL if line else DIM_COL)
            surf.blit(s, (W // 2 - s.get_width() // 2, H // 2 - 30 + i * 24))

        # Piscar "pressione qualquer tecla"
        if (tick // (FPS // 2)) % 2 == 0:
            prompt = self._font_mid.render("Pressione qualquer tecla", True, DIM_COL)
            surf.blit(prompt, (W // 2 - prompt.get_width() // 2, H - 70))

    # ── Tela de game over ─────────────────────────────────────────────────────
    def draw_game_over(self, surf: pg.Surface, world: "World",
                       input_mgr: "InputManager", tick: int):
        self._overlay(surf, 170)

        winner = world.winner()
        if winner:
            wi, wc = winner.player_id, PLAYERS[winner.player_id][0]
            msg    = f"JOGADOR {wi + 1} VENCEU!"
        else:
            wc  = WIN_COL
            msg = "EMPATE!"

        title = self._font_big.render(msg, True, wc)
        surf.blit(title, (W // 2 - title.get_width() // 2, H // 2 - 80))

        # Placar
        for i, snake in enumerate(world.snakes):
            color = PLAYERS[i][0] if snake.alive else DEAD_COL
            line  = f"P{i+1}:  {snake.score} pts  |  tamanho {len(snake.body)}"
            s     = self._font_mid.render(line, True, color)
            surf.blit(s, (W // 2 - s.get_width() // 2, H // 2 + i * 36))

        if (tick // (FPS // 2)) % 2 == 0:
            prompt = self._font_small.render("R → reiniciar   ESC → sair", True, DIM_COL)
            surf.blit(prompt, (W // 2 - prompt.get_width() // 2, H - 50))
