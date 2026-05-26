"""
Snake Multiplayer Local — ponto de entrada.

Cenas: START → PLAYING → GAME_OVER → (PLAYING | quit)

Controles teclado (fallback):
  P1: W A S D
  P2: ↑ ↓ ← →
  R: reiniciar (na tela de game over)
  ESC: sair

Gamepad genérico:
  D-pad / analógico esquerdo → direção
  Hot-plug automático (qualquer gamepad SDL)
"""

import sys
import pygame as pg
from config import *
from input import InputManager
from world import World
from hud import HUD


# ── Cenas ──────────────────────────────────────────────────────────────────────
START    = "start"
PLAYING  = "playing"
GAMEOVER = "gameover"


def main():
    pg.init()
    pg.joystick.init()
    pg.display.set_caption("🐍 Snake Multiplayer")
    screen = pg.display.set_mode((W, H))
    clock  = pg.time.Clock()

    input_mgr = InputManager(num_players=2)
    hud       = HUD()
    world     = World()
    scene     = START
    tick      = 0

    while True:
        events = pg.event.get()

        # ── Eventos globais ─────────────────────────────────────────────────
        input_mgr.process_events(events)

        for ev in events:
            if ev.type == pg.QUIT:
                pg.quit(); sys.exit()
            if ev.type == pg.KEYDOWN and ev.key == pg.K_ESCAPE:
                pg.quit(); sys.exit()
            if ev.type == pg.KEYDOWN and ev.key == pg.K_r and scene == GAMEOVER:
                world = World()
                scene = PLAYING
                tick  = 0

        # ── Lê input ────────────────────────────────────────────────────────
        states = input_mgr.update()

        # ── Máquina de cenas ────────────────────────────────────────────────
        if scene == START:
            any_key = any(ev.type in (pg.KEYDOWN, pg.JOYBUTTONDOWN)
                          for ev in events)
            if any_key:
                scene = PLAYING
                tick  = 0

        elif scene == PLAYING:
            still_going = world.update(states)
            tick += 1
            if not still_going or world.game_over:
                scene = GAMEOVER
                tick  = 0

        elif scene == GAMEOVER:
            pass   # aguarda R ou ESC

        # ── Render ──────────────────────────────────────────────────────────
        screen.fill(BG)
        hud.draw_grid(screen)
        world.draw(screen)
        hud.draw_hud(screen, world, input_mgr)

        if scene == START:
            hud.draw_start_screen(screen, input_mgr, tick)
        elif scene == GAMEOVER:
            hud.draw_game_over(screen, world, input_mgr, tick)

        pg.display.flip()
        clock.tick(FPS)
        tick = tick if scene != PLAYING else tick  # mantém tick global p/ blink


if __name__ == "__main__":
    main()
