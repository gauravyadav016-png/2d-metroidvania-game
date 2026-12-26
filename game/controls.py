"""Input System: turns keyboard keys into game commands."""

from dataclasses import dataclass

import pygame

LEFT_KEYS = (pygame.K_a, pygame.K_LEFT)
RIGHT_KEYS = (pygame.K_d, pygame.K_RIGHT)
JUMP_KEY = pygame.K_SPACE
DASH_KEYS = (pygame.K_LSHIFT, pygame.K_RSHIFT)
HEAL_KEY = pygame.K_h


@dataclass
class Controls:
    """What the user is asking the player character to do in this frame."""

    move: int = 0  # -1 = left, 0 = no movement, 1 = right
    jump: bool = False
    jump_released: bool = False
    dash: bool = False
    heal: bool = False


def read_controls(events, held_keys):
    """Movement uses keys that are held down; actions use single key presses."""
    controls = Controls()
    controls.move = any(held_keys[k] for k in RIGHT_KEYS) - any(held_keys[k] for k in LEFT_KEYS)

    for event in events:
        if event.type == pygame.KEYDOWN:
            if event.key == JUMP_KEY:
                controls.jump = True
            elif event.key in DASH_KEYS:
                controls.dash = True
            elif event.key == HEAL_KEY:
                controls.heal = True
        elif event.type == pygame.KEYUP and event.key == JUMP_KEY:
            controls.jump_released = True

    return controls
