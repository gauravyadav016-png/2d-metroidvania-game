"""Physics System and Collision Detection System."""

from game.settings import GRAVITY, MAX_FALL_SPEED


def approach(value, target, step):
    """Move value towards target by at most step (used for acceleration and friction)."""
    if value < target:
        return min(value + step, target)
    return max(value - step, target)


def apply_gravity(speed, dt):
    """Return the new vertical speed and the distance moved in dt seconds.

    Speed uses v = u + at. Distance uses average speed x time, which is the
    same as s = ut + 1/2 at^2. Positive values point down the screen.
    """
    new_speed = min(speed + GRAVITY * dt, MAX_FALL_SPEED)
    distance = (speed + new_speed) / 2 * dt
    return new_speed, distance


def move_horizontally(body, distance, solids):
    """Move the body sideways and stop at walls. Returns True if a wall was hit.

    This is bounding box collision: if two rectangles overlap after the move,
    the body is placed exactly against the edge of the solid one.
    """
    body.x += distance
    hit = False
    for i in body.collidelistall(solids):
        hit = True
        if distance > 0:
            body.right = min(body.right, solids[i].left)
        else:
            body.left = max(body.left, solids[i].right)
    return hit


def move_vertically(body, distance, solids):
    """Move the body up or down and stop at floors and ceilings.

    Returns True if something was hit.
    """
    body.y += distance
    hit = False
    for i in body.collidelistall(solids):
        hit = True
        if distance > 0:
            body.bottom = min(body.bottom, solids[i].top)
        else:
            body.top = max(body.top, solids[i].bottom)
    return hit


def find_wall(body, solids):
    """Return -1 if a wall touches the left side, 1 for the right side, 0 for none."""
    if body.move(-1, 0).collidelist(solids) != -1:
        return -1
    if body.move(1, 0).collidelist(solids) != -1:
        return 1
    return 0
