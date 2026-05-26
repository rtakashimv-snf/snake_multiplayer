"""
SNAKE MULTIPLAYER — Camada de entrada unificada
Mesmo padrão do projeto Asteroides: KeyboardSource + GamepadSource + InputManager.

Controles de teclado (fallback):
  P1: W A S D
  P2: ↑ ↓ ← →

Gamepad (SDL genérico / XInput):
  D-pad  → direção
  Analógico esquerdo → direção (zona morta 40%)
  Qualquer botão → confirma no menu
"""

from __future__ import annotations
import pygame as pg
from dataclasses import dataclass, field
from typing import Optional

# ── Constantes SDL genérico ────────────────────────────────────────────────────
AXIS_LEFT_X  = 0
AXIS_LEFT_Y  = 1
AXIS_DEAD    = 0.40   # zona morta — evita drift

# Direções normalizadas
UP    = ( 0, -1)
DOWN  = ( 0,  1)
LEFT  = (-1,  0)
RIGHT = ( 1,  0)
NONE  = ( 0,  0)

DIRS = [UP, DOWN, LEFT, RIGHT]


# ── Estado normalizado por frame ───────────────────────────────────────────────
@dataclass
class InputState:
    direction: tuple = NONE   # UP / DOWN / LEFT / RIGHT / NONE
    confirm:   bool  = False  # qualquer botão de confirmação (menu)
    pause:     bool  = False  # start / escape


# ── Fontes de input ────────────────────────────────────────────────────────────
class KeyboardSource:
    """Teclado — dois layouts fixos por índice de jogador."""

    LAYOUTS = [
        # P1: WASD
        {
            pg.K_w: UP,    pg.K_s: DOWN,
            pg.K_a: LEFT,  pg.K_d: RIGHT,
        },
        # P2: setas
        {
            pg.K_UP: UP,    pg.K_DOWN: DOWN,
            pg.K_LEFT: LEFT, pg.K_RIGHT: RIGHT,
        },
    ]
    CONFIRM_KEYS = [pg.K_RETURN, pg.K_KP_ENTER, pg.K_SPACE, pg.K_f, pg.K_KP0]
    PAUSE_KEYS   = [pg.K_ESCAPE, pg.K_p]

    def __init__(self, player_index: int):
        self._map = self.LAYOUTS[player_index % len(self.LAYOUTS)]

    def label(self) -> str:
        names = {v: k for k, v in self._map.items()}
        arrows = {UP:"↑", DOWN:"↓", LEFT:"←", RIGHT:"→"}
        keys   = {UP:"W",  DOWN:"S",  LEFT:"A",  RIGHT:"D"} if pg.K_w in self._map.values() else \
                 {v: pg.key.name(k) for k,v in self._map.items()}
        labels = {d: keys.get(d,"?") for d in DIRS}
        return f"[{labels[UP]}/{labels[DOWN]}/{labels[LEFT]}/{labels[RIGHT]}]"

    def read(self, pressed) -> InputState:
        direction = NONE
        for key, d in self._map.items():
            if pressed[key]:
                direction = d
                break
        confirm = any(pressed[k] for k in self.CONFIRM_KEYS)
        pause   = any(pressed[k] for k in self.PAUSE_KEYS)
        return InputState(direction=direction, confirm=confirm, pause=pause)


class GamepadSource:
    """Gamepad SDL genérico com hot-plug."""

    BTN_CONFIRM = {0, 1, 2, 3, 4, 5, 7}   # A/B/X/Y/LB/RB/Start
    BTN_PAUSE   = {6, 7}                    # Back / Start

    def __init__(self, joystick: pg.joystick.Joystick):
        self._joy = joystick
        self._joy.init()

    @property
    def instance_id(self) -> int:
        return self._joy.get_instance_id()

    def label(self) -> str:
        return f"🎮 {self._joy.get_name()[:18]}"

    def read(self, _pressed) -> InputState:
        joy = self._joy

        # ── Direção: D-pad primeiro, depois analógico ──────────────────────
        direction = NONE

        if joy.get_numhats() > 0:
            hx, hy = joy.get_hat(0)
            if hx ==  1: direction = RIGHT
            elif hx == -1: direction = LEFT
            elif hy ==  1: direction = UP
            elif hy == -1: direction = DOWN

        if direction == NONE and joy.get_numaxes() >= 2:
            ax = joy.get_axis(AXIS_LEFT_X)
            ay = joy.get_axis(AXIS_LEFT_Y)
            if abs(ax) >= AXIS_DEAD or abs(ay) >= AXIS_DEAD:
                if abs(ax) >= abs(ay):
                    direction = RIGHT if ax > 0 else LEFT
                else:
                    direction = DOWN if ay > 0 else UP

        # ── Botões ─────────────────────────────────────────────────────────
        confirm = any(
            joy.get_button(b) for b in self.BTN_CONFIRM
            if b < joy.get_numbuttons()
        )
        pause = any(
            joy.get_button(b) for b in self.BTN_PAUSE
            if b < joy.get_numbuttons()
        )

        return InputState(direction=direction, confirm=confirm, pause=pause)

    def is_alive(self) -> bool:
        try:
            self._joy.get_instance_id()
            return True
        except Exception:
            return False


# ── Gerenciador central ────────────────────────────────────────────────────────
class InputManager:
    """
    Gerencia até N jogadores.
    - Slots 0..N-1 iniciam com KeyboardSource.
    - Gamepads conectados se associam ao primeiro slot sem gamepad.
    - Hot-plug: JOYDEVICEADDED / JOYDEVICEREMOVED processados em process_events().
    """

    def __init__(self, num_players: int = 2):
        self.num_players = num_players
        self._sources: list[KeyboardSource | GamepadSource] = [
            KeyboardSource(i) for i in range(num_players)
        ]
        self._states:  list[InputState] = [InputState() for _ in range(num_players)]

        pg.joystick.init()
        # Inicializa gamepads já conectados
        for i in range(pg.joystick.get_count()):
            self._attach_gamepad(pg.joystick.Joystick(i))

    # ── Eventos ────────────────────────────────────────────────────────────────
    def process_events(self, events: list[pg.event.Event]):
        for ev in events:
            if ev.type == pg.JOYDEVICEADDED:
                try:
                    joy = pg.joystick.Joystick(ev.device_index)
                    self._attach_gamepad(joy)
                except Exception:
                    pass
            elif ev.type == pg.JOYDEVICEREMOVED:
                self._detach_gamepad(ev.instance_id)

    def _attach_gamepad(self, joy: pg.joystick.Joystick):
        """Associa gamepad ao primeiro slot que ainda usa teclado."""
        gp = GamepadSource(joy)
        for i, src in enumerate(self._sources):
            if isinstance(src, KeyboardSource):
                self._sources[i] = gp
                return
        # Todos os slots têm gamepad — descarta

    def _detach_gamepad(self, instance_id: int):
        """Volta o slot ao teclado quando o gamepad é desconectado."""
        for i, src in enumerate(self._sources):
            if isinstance(src, GamepadSource) and src.instance_id == instance_id:
                self._sources[i] = KeyboardSource(i)
                return

    # ── Leitura ────────────────────────────────────────────────────────────────
    def update(self) -> list[InputState]:
        pressed = pg.key.get_pressed()
        self._states = [src.read(pressed) for src in self._sources]
        return self._states

    def source_label(self, player_index: int) -> str:
        return self._sources[player_index].label()
