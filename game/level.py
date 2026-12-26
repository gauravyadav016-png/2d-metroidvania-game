"""Environment System: builds the platforms and obstacles from a text map.

Symbols used in the map file:
    #  solid ground, wall or platform      ^  spikes (obstacle)
    B  wooden crate (solid)                C  coin
    P  player start position               G  goal portal
    .  empty space
"""

from pathlib import Path

import pygame

from game.settings import TILE

LEVELS_FOLDER = Path(__file__).parent.parent / "levels"


class Level:
    def __init__(self, rows):
        self.rows = rows
        self.width = len(rows[0]) * TILE
        self.height = len(rows) * TILE

        self.solids = []  # rectangles that block the player
        self.spikes = []  # rectangles that hurt the player
        self.coins = []
        self.start = None
        self.goal = None

        for row, line in enumerate(rows):
            for column, symbol in enumerate(line):
                tile = pygame.Rect(column * TILE, row * TILE, TILE, TILE)
                if symbol in "#B":
                    self.solids.append(tile)
                elif symbol == "^":
                    # Smaller than the tile, so that only a real touch hurts
                    self.spikes.append(pygame.Rect(tile.x + 8, tile.y + 16, TILE - 16, TILE - 16))
                elif symbol == "C":
                    self.coins.append(tile.inflate(-18, -18))
                elif symbol == "P":
                    self.start = tile.midbottom
                elif symbol == "G":
                    self.goal = tile


def load_level(number):
    return Level((LEVELS_FOLDER / f"level{number}.txt").read_text().split())
