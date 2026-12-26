"""Draws the game with simple shapes, so no image files are needed."""

import pygame

from game.settings import (
    BACKGROUND, CLOTHES, CRATE, CRATE_DARK, DASH_TRAIL, GOLD, GOLD_DARK, GRASS,
    GROUND, HAIR, HEAL_GLOW, HEART, HEART_EMPTY, LEVEL_COUNT, MAX_HEALTH, OUTLINE,
    PORTAL, SCREEN_HEIGHT, SCREEN_WIDTH, SKIN, SPIKE, STUD, TILE, TITLE, WHITE,
)

HELP_LINES = [
    "A / D or Arrow keys  -  Move",
    "Space  -  Jump  (in the air next to a wall: Wall Jump)",
    "Shift  -  Dash",
    "H  -  Heal  (on the ground, when a heart is missing)",
    "R  -  Restart level        Esc  -  Quit",
]


class Renderer:
    def __init__(self, window):
        self.window = window
        self.font = pygame.font.Font(None, 28)
        self.big_font = pygame.font.Font(None, 72)
        self.level = None
        self.background = None

    def draw(self, game):
        player, level = game.player, game.level

        # The ground never changes, so it is drawn once per level and then reused
        if level is not self.level:
            self.level = level
            self.background = self.draw_level(level)

        # The camera follows the player but never shows anything outside the level
        camera = player.body.centerx - SCREEN_WIDTH / 2
        camera = int(max(0, min(camera, level.width - SCREEN_WIDTH)))

        self.window.blit(self.background, (-camera, 0))
        for coin in level.coins:
            self.draw_coin(coin.move(-camera, 0))
        self.draw_goal(level.goal.move(-camera, 0))
        self.draw_player(player, camera)
        self.draw_hud(game)

        coins = f"Coins collected: {game.coins_collected}"
        if game.screen_name == "start":
            self.draw_message(TITLE, HELP_LINES + ["", "Press ENTER to start"])
        elif game.screen_name == "level complete":
            title = f"Level {game.level_number} Complete!"
            self.draw_message(title, [coins, "", "Press ENTER for the next level"])
        elif game.screen_name == "won":
            self.draw_message("You Finished the Game!", [coins, "", "Press ENTER to play again"])

    # ---------- Environment ----------

    def draw_level(self, level):
        surface = pygame.Surface((level.width, level.height))
        surface.fill(BACKGROUND)
        for row, line in enumerate(level.rows):
            for column, symbol in enumerate(line):
                tile = pygame.Rect(column * TILE, row * TILE, TILE, TILE)
                if symbol == "#":
                    self.draw_ground(surface, level.rows, row, column, tile)
                elif symbol == "B":
                    pygame.draw.rect(surface, CRATE, tile)
                    pygame.draw.rect(surface, CRATE_DARK, tile, 4)
                    pygame.draw.line(surface, CRATE_DARK, tile.midleft, tile.midright, 4)
                elif symbol == "^":
                    for x in (tile.x, tile.x + TILE // 2):
                        points = [(x, tile.bottom), (x + 10, tile.y + 12), (x + 20, tile.bottom)]
                        pygame.draw.polygon(surface, SPIKE, points)
        return surface

    def draw_ground(self, surface, rows, row, column, tile):
        """Draw one ground tile, with a white outline on the sides that face open space."""
        pygame.draw.rect(surface, GROUND, tile)

        def is_open(r, c):
            return 0 <= r < len(rows) and 0 <= c < len(rows[0]) and rows[r][c] != "#"

        x, y = tile.topleft
        if is_open(row - 1, column):  # top side, with grass
            for i in range(4, TILE, 9):
                pygame.draw.line(surface, GRASS, (x + i, y), (x + i + 2, y - 5 - i % 4), 2)
            pygame.draw.rect(surface, STUD, (x + 14, y + 2, 10, 6))
            pygame.draw.line(surface, OUTLINE, (x, y), (x + TILE - 1, y), 2)
        if is_open(row + 1, column):  # bottom side
            pygame.draw.rect(surface, STUD, (x + 14, y + TILE - 8, 10, 6))
            pygame.draw.line(surface, OUTLINE, (x, y + TILE - 2), (x + TILE - 1, y + TILE - 2), 2)
        if is_open(row, column - 1):  # left side
            pygame.draw.rect(surface, STUD, (x + 2, y + 14, 6, 10))
            pygame.draw.line(surface, OUTLINE, (x, y), (x, y + TILE - 1), 2)
        if is_open(row, column + 1):  # right side
            pygame.draw.rect(surface, STUD, (x + TILE - 8, y + 14, 6, 10))
            pygame.draw.line(surface, OUTLINE, (x + TILE - 2, y), (x + TILE - 2, y + TILE - 1), 2)

    def draw_coin(self, coin):
        pygame.draw.ellipse(self.window, GOLD, coin.inflate(-4, 0))
        pygame.draw.ellipse(self.window, GOLD_DARK, coin.inflate(-4, 0), 3)

    def draw_goal(self, goal):
        portal = pygame.Rect(goal.x, goal.y - TILE, TILE, TILE * 2)
        pygame.draw.ellipse(self.window, PORTAL, portal)
        pygame.draw.ellipse(self.window, WHITE, portal, 3)

    # ---------- Player ----------

    def draw_player(self, player, camera):
        # Blink while the player cannot be hurt
        if player.hurt_timer > 0 and int(player.hurt_timer * 12) % 2 == 0:
            return

        body = pygame.Rect(player.body).move(-camera, 0)
        x, y, side = body.centerx, body.y, player.facing
        state = player.state

        if state == "DASH":
            for i in (1, 2, 3):
                trail = body.move(-side * 16 * i, 0).inflate(-6 * i, -6 * i)
                pygame.draw.rect(self.window, DASH_TRAIL, trail, border_radius=8)
        elif state == "HEAL":
            pygame.draw.circle(self.window, HEAL_GLOW, body.center, 32, 4)

        # Legs: the position changes with the state, which gives a simple animation
        if state == "RUN":
            step = 7 if int(player.body.x / 18) % 2 == 0 else 2
        else:
            step = {"JUMP": 3, "FALL": 7, "DASH": 9}.get(state, 4)
        for leg in (-step, step):
            pygame.draw.line(self.window, CLOTHES, (x, y + 24), (x + leg, body.bottom - 1), 5)

        pygame.draw.rect(self.window, CLOTHES, (x - 7, y + 15, 14, 12), border_radius=4)
        pygame.draw.circle(self.window, SKIN, (x, y + 10), 9)
        pygame.draw.circle(self.window, CLOTHES, (x + side * 4, y + 10), 2)
        hair = [(x + side * 9, y + 5), (x + side * 5, y - 2), (x - side * 14, y - 1), (x - side * 9, y + 10)]
        pygame.draw.polygon(self.window, HAIR, hair)

    # ---------- Text and hearts ----------

    def draw_hud(self, game):
        player = game.player
        for i in range(MAX_HEALTH):
            self.draw_heart(24 + i * 32, 22, HEART if i < player.health else HEART_EMPTY)
        self.draw_coin(pygame.Rect(14, 42, 22, 22))
        self.window.blit(self.font.render(str(game.coins_collected), True, WHITE), (44, 45))

        level = self.font.render(f"Level {game.level_number} / {LEVEL_COUNT}", True, WHITE)
        self.window.blit(level, level.get_rect(midtop=(SCREEN_WIDTH // 2, 12)))

        dash = "ready" if player.dash_cooldown == 0 else "wait"
        text = self.font.render(f"State: {player.state}     Dash: {dash}", True, WHITE)
        self.window.blit(text, (SCREEN_WIDTH - 270, 12))

    def draw_heart(self, x, y, color):
        pygame.draw.circle(self.window, color, (x - 5, y - 3), 7)
        pygame.draw.circle(self.window, color, (x + 6, y - 3), 7)
        pygame.draw.polygon(self.window, color, [(x - 11, y), (x + 12, y), (x, y + 13)])

    def draw_message(self, title, lines):
        """Darken the screen and show centred text."""
        shade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        shade.set_alpha(190)
        self.window.blit(shade, (0, 0))

        image = self.big_font.render(title, True, GOLD)
        self.window.blit(image, image.get_rect(center=(SCREEN_WIDTH // 2, 170)))
        for i, line in enumerate(lines):
            image = self.font.render(line, True, WHITE)
            self.window.blit(image, image.get_rect(center=(SCREEN_WIDTH // 2, 260 + i * 36)))
