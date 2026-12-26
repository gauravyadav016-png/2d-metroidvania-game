"""Automatic tests for the test plan in the report (TC01 to TC12).

Run with:  python -m unittest -v
No window is opened: the tests send commands directly to the game logic.
"""

import unittest

import pygame

from game.controls import Controls, read_controls
from game.game import Game
from game.level import Level, load_level
from game.player import Player
from game.settings import GRAVITY, JUMP_SPEED, LEVEL_COUNT, MAX_HEALTH, MOVE_SPEED, TILE

DT = 1 / 60

# A small room: walls on both sides and a platform in the middle
ROOM = Level([
    "####################",
    "#..................#",
    "#..................#",
    "#..................#",
    "#..................#",
    "#.......###........#",
    "#..................#",
    "#...P..............#",
    "####################",
])


def run(player, seconds, **commands):
    """Hold the given commands for some time."""
    for _ in range(round(seconds / DT)):
        player.update(Controls(**commands), ROOM.solids, DT)


def press(player, **commands):
    """Send the given commands for one frame only."""
    player.update(Controls(**commands), ROOM.solids, DT)


class MechanicsTests(unittest.TestCase):
    def setUp(self):
        self.player = Player(ROOM.start)
        run(self.player, 0.1)  # let the player settle on the ground
        self.start_x = self.player.body.x
        self.floor = self.player.body.bottom

    def test_tc01_move_right(self):
        run(self.player, 0.5, move=1)
        self.assertGreater(self.player.body.x, self.start_x)
        self.assertEqual(self.player.speed_x, MOVE_SPEED)

    def test_tc02_move_left(self):
        run(self.player, 0.2, move=-1)
        self.assertLess(self.player.body.x, self.start_x)

    def test_tc03_jump(self):
        press(self.player, jump=True)
        self.assertLess(self.player.speed_y, 0)
        self.assertEqual(self.player.state, "JUMP")

    def test_tc03_no_second_jump_in_the_air(self):
        press(self.player, jump=True)
        run(self.player, 0.2)
        speed = self.player.speed_y
        press(self.player, jump=True)
        self.assertGreater(self.player.speed_y, speed)  # only gravity acted

    def test_tc03_jump_height_matches_formula(self):
        """The highest point should be u^2 / 2g, which follows from v = u + at."""
        press(self.player, jump=True)
        highest = self.player.body.bottom
        while self.player.speed_y < 0:
            press(self.player)
            highest = min(highest, self.player.body.bottom)
        self.assertAlmostEqual(self.floor - highest, JUMP_SPEED ** 2 / (2 * GRAVITY), delta=2)

    def test_tc04_release_stops_player(self):
        run(self.player, 0.5, move=1)
        run(self.player, 0.3)
        self.assertEqual(self.player.speed_x, 0)

    def test_tc05_dash(self):
        press(self.player, dash=True)
        self.assertEqual(self.player.state, "DASH")
        self.assertGreater(self.player.speed_x, MOVE_SPEED)
        run(self.player, 0.5)
        self.assertNotEqual(self.player.state, "DASH")  # it ends by itself

    def test_tc05_dash_has_cooldown(self):
        press(self.player, dash=True)
        run(self.player, 0.3)
        press(self.player, dash=True)
        self.assertNotEqual(self.player.state, "DASH")

    def test_tc06_wall_contact(self):
        run(self.player, 1, move=-1)
        self.assertEqual(self.player.wall, -1)
        self.assertEqual(self.player.body.left, TILE)

    def test_tc07_wall_jump(self):
        run(self.player, 1, move=-1)
        press(self.player, jump=True)
        run(self.player, 0.4, move=-1)  # in the air, still touching the left wall
        press(self.player, jump=True)
        self.assertGreater(self.player.speed_x, 0)  # away from the wall
        self.assertLess(self.player.speed_y, 0)     # and upwards

    def test_tc08_heal(self):
        self.player.health = 2
        press(self.player, heal=True)
        self.assertEqual(self.player.state, "HEAL")
        run(self.player, 0.7)
        self.assertEqual(self.player.health, 3)

    def test_tc08_heal_not_allowed(self):
        press(self.player, heal=True)  # health is already full
        self.assertEqual(self.player.heal_timer, 0)

        self.player.health = 2
        press(self.player, jump=True)
        press(self.player, heal=True)  # the player is in the air
        self.assertEqual(self.player.heal_timer, 0)

    def test_tc09_land_on_platform(self):
        platform = pygame.Rect(8 * TILE, 5 * TILE, 3 * TILE, TILE)
        self.player.body.midbottom = (platform.centerx, platform.top - 60)
        run(self.player, 1)
        self.assertTrue(self.player.on_ground)
        self.assertEqual(self.player.body.bottom, platform.top)

    def test_tc10_solid_objects_block_the_player(self):
        """Dash into a wall, and jump into a ceiling, at a low frame rate."""
        self.player.body.right = 19 * TILE - 50
        for _ in range(15):
            self.player.update(Controls(move=1, dash=True), ROOM.solids, 1 / 30)
        self.assertEqual(self.player.body.right, 19 * TILE)

        self.player.body.midbottom = (9.5 * TILE, self.floor)
        self.player.speed_x = 0
        press(self.player)
        press(self.player, jump=True)
        for _ in range(30):
            press(self.player)
            self.assertGreaterEqual(self.player.body.top, 6 * TILE)


class LevelTests(unittest.TestCase):
    def test_level_maps_are_valid(self):
        for number in range(1, LEVEL_COUNT + 1):
            with self.subTest(level=number):
                level = load_level(number)
                self.assertEqual({len(row) for row in level.rows}, {len(level.rows[0])})
                self.assertIsNotNone(level.start)
                self.assertIsNotNone(level.goal)

    def test_tc10_spikes_hurt_once_then_restart_at_zero(self):
        game = Game()
        spike = game.level.spikes[0]
        game.player.body.midbottom = spike.midbottom
        game.update(Controls(), DT)
        self.assertEqual(game.player.health, MAX_HEALTH - 1)
        game.update(Controls(), DT)
        self.assertEqual(game.player.health, MAX_HEALTH - 1)  # protected for a moment

        game.player.health = 1
        game.player.hurt_timer = 0
        game.player.body.midbottom = spike.midbottom
        game.update(Controls(), DT)
        self.assertEqual(game.player.health, MAX_HEALTH)
        self.assertEqual(game.player.body.midbottom, game.level.start)

    def play_level(self, number, use_dash=True, use_wall_jump=True):
        """A simple bot walks right and uses abilities when it needs them."""
        game = Game()
        game.start_level(number)
        game.screen_name = "playing"
        dashes = wall_jumps = 0

        for _ in range(60 * 60):  # at most 60 seconds of game time
            player, level = game.player, game.level
            body = player.body

            # What is in front of the player, and what is under the front foot?
            blocked = body.move(20, 0).collidelist(level.solids) != -1
            foot = pygame.Rect(body.right, body.bottom, 10, level.height)
            ground = min(level.solids[i].top for i in foot.collidelistall(level.solids))
            over_spikes = any(level.spikes[i].top < ground for i in foot.collidelistall(level.spikes))
            at_edge = ground > body.bottom + 5
            # A wall that hangs from the ceiling cannot be climbed over: drop and walk below it
            hanging_wall = pygame.Rect(body.right, TILE, 5, 5).collidelist(level.solids) != -1

            controls = Controls(move=1)
            if player.on_ground:
                controls.jump = blocked or at_edge
            elif player.wall == 1 and player.speed_y > -100 and use_wall_jump and not hanging_wall:
                controls.jump = True
                wall_jumps += 1
            elif over_spikes and player.speed_y > 500 and player.dash_cooldown == 0 and use_dash:
                controls.dash = True
                dashes += 1

            game.update(controls, DT)
            if game.screen_name != "playing":
                break
        return game, dashes, wall_jumps

    def test_tc11_and_tc12_every_level_can_be_completed(self):
        for number in range(1, LEVEL_COUNT + 1):
            with self.subTest(level=number):
                game, dashes, wall_jumps = self.play_level(number)
                expected = "won" if number == LEVEL_COUNT else "level complete"
                self.assertEqual(game.screen_name, expected)
                self.assertEqual(game.player.health, MAX_HEALTH)
                self.assertGreater(dashes + wall_jumps, 0)

    def test_tc12_wide_gap_needs_the_dash(self):
        game, _, _ = self.play_level(1, use_dash=False)
        self.assertLess(game.player.health, MAX_HEALTH)

    def test_tc12_walls_need_the_wall_jump(self):
        game, _, _ = self.play_level(1, use_wall_jump=False)
        self.assertEqual(game.screen_name, "playing")

    def test_levels_follow_each_other_and_coins_are_kept(self):
        game = Game()
        game.press_enter()
        for number in range(1, LEVEL_COUNT + 1):
            self.assertEqual(game.level_number, number)
            game.coins_collected += 1
            game.player.body.center = game.level.goal.center
            game.update(Controls(), DT)
            self.assertNotEqual(game.screen_name, "playing")
            if number < LEVEL_COUNT:
                game.press_enter()
        self.assertEqual(game.screen_name, "won")
        self.assertEqual(game.coins_collected, LEVEL_COUNT)

        game.press_enter()  # play again
        self.assertEqual((game.level_number, game.coins_collected), (1, 0))

    def test_restarting_a_level_removes_only_its_own_coins(self):
        game = Game()
        game.coins_saved = 5
        game.start_level(3)
        game.coins_collected += 2
        game.start_level(3)
        self.assertEqual((game.level_number, game.coins_collected), (3, 5))


class InputTests(unittest.TestCase):
    def test_keys_become_commands(self):
        def key(kind, code):
            return pygame.event.Event(kind, key=code)

        held = dict.fromkeys((pygame.K_a, pygame.K_LEFT, pygame.K_d, pygame.K_RIGHT), False)
        held[pygame.K_RIGHT] = True
        events = [
            key(pygame.KEYDOWN, pygame.K_SPACE),
            key(pygame.KEYDOWN, pygame.K_LSHIFT),
            key(pygame.KEYDOWN, pygame.K_h),
            key(pygame.KEYUP, pygame.K_SPACE),
        ]
        expected = Controls(move=1, jump=True, jump_released=True, dash=True, heal=True)
        self.assertEqual(read_controls(events, held), expected)
        self.assertEqual(read_controls([], dict.fromkeys(held, False)), Controls())


if __name__ == "__main__":
    unittest.main()
