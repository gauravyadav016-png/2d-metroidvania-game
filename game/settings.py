"""All the numbers and colours of the game in one place.

Distances are in pixels, times in seconds, speeds in pixels per second.
Change a value here to see how it affects the movement.
"""

# Window
TITLE = "2D Metroidvania Game"
SCREEN_WIDTH = 960
SCREEN_HEIGHT = 640
FPS = 60
TILE = 40  # size of one square of the level map

LEVEL_COUNT = 5  # number of map files in the levels folder

# Horizontal movement
MOVE_SPEED = 260
ACCELERATION = 2400  # how fast the player speeds up
FRICTION = 2600      # how fast the player stops when no key is held

# Jumping and gravity
GRAVITY = 1800
JUMP_SPEED = 680
MAX_FALL_SPEED = 900

# Dash
DASH_SPEED = 750
DASH_TIME = 0.15
DASH_COOLDOWN = 0.8

# Wall jump: push away from the wall, and upwards
WALL_JUMP_PUSH = 380
WALL_JUMP_SPEED = 620

# Health and healing
MAX_HEALTH = 4
HEAL_AMOUNT = 1
HEAL_TIME = 0.6      # the player stands still this long while healing
HEAL_COOLDOWN = 2.0
HURT_TIME = 1.0      # the player cannot be hurt again during this time
HURT_BOUNCE = 420    # spikes throw the player upwards

# Colours (red, green, blue)
BACKGROUND = (50, 24, 62)
GROUND = (24, 17, 48)
OUTLINE = (240, 235, 245)
STUD = (214, 80, 106)
GRASS = (62, 150, 84)
CRATE = (140, 108, 58)
CRATE_DARK = (84, 62, 32)
SPIKE = (200, 200, 215)
GOLD = (242, 178, 62)
GOLD_DARK = (190, 120, 30)
HEART = (196, 38, 62)
HEART_EMPTY = (84, 50, 80)
SKIN = (250, 226, 205)
HAIR = (240, 140, 40)
CLOTHES = (18, 14, 26)
HEAL_GLOW = (110, 230, 150)
DASH_TRAIL = (150, 110, 190)
PORTAL = (90, 200, 220)
WHITE = (255, 255, 255)
