"""Unit tests for Brickbot Physics."""

import numpy as np
import pytest as pt
from brickbot.physics import Brick, Robot


def test_robot_drive():
    """Test robot position after driving"""
    robot = Robot((0.0, 0.0, 0.0), 0.1)

    robot.drive((1.0, 0.0))
    assert robot.configuration == (0.1, 0.0, 0.0)


def test_brick_drop():
    """Test robot position after drop"""
    brick = Brick((0.0, 0.0, 5.0), 9.81, 0.5, 0.1)

    brick.drop_gravity()
    assert brick.position == pt.approx((0.0, 0.0, 4.95095))


def test_robot_slide_ramp():
    """Test robot position after sliding on ramp"""
    brick = Brick((0.0, 0.0, 1.0), 9.81, 0.5, 0.1)

    brick.slide_ramp(np.pi / 6)
    assert brick.position == pt.approx((-0.02124, 0.0, 0.98774), abs=1e-5)
