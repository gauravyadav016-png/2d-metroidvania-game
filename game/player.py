"""Player Movement System and Ability System (dash, wall jump, healing)."""

import pygame

from game import physics
from game.settings import (
    ACCELERATION, DASH_COOLDOWN, DASH_SPEED, DASH_TIME, FRICTION, HEAL_AMOUNT,
    HEAL_COOLDOWN, HEAL_TIME, HURT_BOUNCE, HURT_TIME, JUMP_SPEED, MAX_HEALTH,
    MOVE_SPEED, WALL_JUMP_PUSH, WALL_JUMP_SPEED,
)


class Player:
    WIDTH = 26
    HEIGHT = 34

    def __init__(self, position):
        # FRect is a rectangle that can store decimal positions
        self.body = pygame.FRect(0, 0, self.WIDTH, self.HEIGHT)
        self.body.midbottom = position

        self.speed_x = 0
        self.speed_y = 0
        self.facing = 1  # 1 = right, -1 = left
        self.on_ground = False
        self.wall = 0    # -1 = wall on the left, 1 = wall on the right
        self.health = MAX_HEALTH

        # Timers count down to zero. An ability is active or blocked while its timer runs.
        self.dash_timer = 0
        self.dash_cooldown = 0
        self.heal_timer = 0
        self.heal_cooldown = 0
        self.hurt_timer = 0

    def update(self, controls, solids, dt):
        """Run one frame: timers -> actions -> movement -> physics and collision."""
        self.update_timers(dt)

        if self.heal_timer == 0:  # the player cannot act while healing
            if controls.move != 0 and self.dash_timer == 0:
                self.facing = controls.move
            if controls.jump:
                self.jump()
            if controls.jump_released and self.speed_y < 0:
                self.speed_y *= 0.5  # a short key press gives a short jump
            if controls.dash:
                self.dash()
            if controls.heal:
                self.heal()

        if self.dash_timer > 0:
            # A dash is a fast straight line, so gravity is ignored
            self.speed_x = self.facing * DASH_SPEED
            self.speed_y = 0
            fall_distance = 0
        else:
            self.walk(0 if self.heal_timer > 0 else controls.move, dt)
            self.speed_y, fall_distance = physics.apply_gravity(self.speed_y, dt)

        self.move(fall_distance, solids, dt)

    def update_timers(self, dt):
        was_healing = self.heal_timer > 0

        self.dash_timer = max(0, self.dash_timer - dt)
        self.dash_cooldown = max(0, self.dash_cooldown - dt)
        self.heal_timer = max(0, self.heal_timer - dt)
        self.heal_cooldown = max(0, self.heal_cooldown - dt)
        self.hurt_timer = max(0, self.hurt_timer - dt)

        if was_healing and self.heal_timer == 0:  # healing has just finished
            self.health = min(self.health + HEAL_AMOUNT, MAX_HEALTH)

    # ---------- Movement ----------

    def walk(self, direction, dt):
        """Speed up towards the pressed direction, or slow down if nothing is pressed."""
        rate = ACCELERATION if direction != 0 else FRICTION
        self.speed_x = physics.approach(self.speed_x, direction * MOVE_SPEED, rate * dt)

    def move(self, fall_distance, solids, dt):
        """Change the position (distance = speed x time) and handle collisions."""
        if physics.move_horizontally(self.body, self.speed_x * dt, solids):
            self.speed_x = 0
            self.dash_timer = 0  # hitting a wall ends the dash

        hit = physics.move_vertically(self.body, fall_distance, solids)
        self.on_ground = hit and fall_distance > 0
        if hit:
            self.speed_y = 0

        self.wall = physics.find_wall(self.body, solids)

    # ---------- Abilities ----------

    def jump(self):
        """Normal jump from the ground, or a wall jump when touching a wall in the air."""
        if self.on_ground:
            self.speed_y = -JUMP_SPEED
        elif self.wall != 0:
            self.facing = -self.wall  # turn away from the wall
            self.speed_x = self.facing * WALL_JUMP_PUSH
            self.speed_y = -WALL_JUMP_SPEED

    def dash(self):
        if self.dash_cooldown == 0:
            self.dash_timer = DASH_TIME
            self.dash_cooldown = DASH_COOLDOWN

    def heal(self):
        """Healing needs: standing on the ground, missing health, and no cooldown."""
        if self.on_ground and self.health < MAX_HEALTH and self.heal_cooldown == 0:
            self.heal_timer = HEAL_TIME
            self.heal_cooldown = HEAL_COOLDOWN

    def take_damage(self):
        """Lose one heart, unless the player was hurt a moment ago."""
        if self.hurt_timer == 0:
            self.health -= 1
            self.hurt_timer = HURT_TIME
            self.heal_timer = 0  # being hurt interrupts healing
            self.dash_timer = 0
            self.speed_y = -HURT_BOUNCE

    @property
    def state(self):
        """Name of the current action. Used for the drawing and shown on screen."""
        if self.heal_timer > 0:
            return "HEAL"
        if self.dash_timer > 0:
            return "DASH"
        if not self.on_ground:
            return "JUMP" if self.speed_y < 0 else "FALL"
        return "RUN" if self.speed_x != 0 else "IDLE"
