"""Joins all the systems together and runs the gameplay loop."""

import pygame

from game.controls import read_controls
from game.level import load_level
from game.player import Player
from game.renderer import Renderer
from game.settings import FPS, SCREEN_HEIGHT, SCREEN_WIDTH, TITLE


class Game:
    def __init__(self):
        self.screen_name = "start"  # "start", "playing" or "won"
        self.restart()

    def restart(self):
        self.level = load_level()
        self.player = Player(self.level.start)
        self.coins_collected = 0

    def update(self, controls, dt):
        """Update the game state for one frame."""
        player, level = self.player, self.level
        player.update(controls, level.solids, dt)

        # Obstacles
        if player.body.collidelist(level.spikes) != -1:
            player.take_damage()
            if player.health == 0:
                self.restart()
                return

        # Coins
        coin = player.body.collidelist(level.coins)
        if coin != -1:
            level.coins.pop(coin)
            self.coins_collected += 1

        # Goal
        if player.body.colliderect(level.goal):
            self.screen_name = "won"

    def run(self):
        """Gameplay loop: read input -> update -> draw -> repeat."""
        pygame.init()
        pygame.display.set_caption(TITLE)
        window = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        renderer = Renderer(window, self.level)
        clock = pygame.time.Clock()

        while True:
            # Time since the last frame. The limit keeps one step smaller than a
            # tile, so a slow frame cannot push the player through a wall.
            dt = min(clock.tick(FPS) / 1000, 1 / 30)

            events = pygame.event.get()
            for event in events:
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        return
                    if event.key == pygame.K_r or (
                        event.key == pygame.K_RETURN and self.screen_name != "playing"
                    ):
                        self.restart()
                        self.screen_name = "playing"

            if self.screen_name == "playing":
                self.update(read_controls(events, pygame.key.get_pressed()), dt)

            renderer.draw(self)
            pygame.display.flip()
