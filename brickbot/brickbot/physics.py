"""Model Physics of robot and brick."""

import numpy as np


class Brick:
    """Keep track of the physics of the Brick."""

    def __init__(self, location, gravity, side_length, dt):
        """
        Initialize the brick.

        Args:
        location - The (x,y,z) location of the brick. It is axis aligned.
        gravity - the acceleration due to gravity in m/s^2
        side_length - the side_length of the platform
        dt - timestep in seconds of the physics simulation
        """
        self._location = location
        self._gravity = gravity
        self._side_length = side_length
        self._dt = dt
        self._vz = 0.0
        self._ramp_vel = 0.0

        # distance brick slides from its starting point
        self._brick_slide_distance = 0.0

    @property
    def position(self):
        """
        Get the brick's position.

        Return:
            (x,y,z) location of the brick
        """
        return self._location

    @property
    def brick_slide_distance(self):
        """
        Get the brick's total movement along ramp.

        Return:
            int r distance moved on ramp
        """
        return self._brick_slide_distance

    @position.setter
    def position(self, pos):
        """
        Set the brick's position.

        Args:
           pos - the (x,y,z) location of the brick
        """
        self._location = pos

    def drop_gravity(self):
        """Update the brick's location by having it fall in gravity for one timestep."""
        x, y, z = self._location

        # BEGIN_CITATION [5]
        z_new = z + self._vz * self._dt - 0.5 * self._gravity * self._dt**2
        self._vz = self._vz - (self._gravity * self._dt)
        # END_CITATION

        self._location = (x, y, z_new)

    def slide_ramp(self, radians):
        """
        Update the brick's location as it slides on a frictionless ramp for one timestep.

        Args:
           radians - the angle of the ramp
        """
        x, y, z = self._location
        a = self._gravity * np.sin(radians)
        # displacement along ramp
        dr = self._ramp_vel * self._dt + 0.5 * a * self._dt**2

        x_new = x + dr * np.cos(radians)
        z_new = z - dr * np.sin(radians)

        self._ramp_vel = self._ramp_vel + (a * self._dt)

        # Update brick slide distance -> use to track brick falling off platform
        self._brick_slide_distance += dr

        self._location = (x_new, y, z_new)

    def stop(self):
        """Stop brick vertical velocity."""
        self._vz = 0.0


class Robot:
    """Kepe track of robot state."""

    def __init__(self, config, dt):
        """
        Initialize the Robot.

        Args:
        config - The (x,y,alpha) position of the robot + tilt of the platform.
        dt - timestep in seconds of the physics simulation

        """
        self._config = config
        self._dt = dt

    @property
    def configuration(self):
        """
        Get the robot's configuration.

        Return:
            (x,y,alpha) configuration of the robot
        """
        return self._config

    def drive(self, velocity):
        """
        Update the robot's position after driving for one timestep.

        Args:
           velocity - (dx/dt, dy/dt) relative to the robot's body
        """
        x, y, alpha = self._config
        vx, vy = velocity

        x_new = x + vx * self._dt
        y_new = y + vy * self._dt

        # update config
        self._config = (x_new, y_new, alpha)

    def tilt(self, alpha):
        """
        Tilt the platform to the specified angle.

        Args:
           alpha - the angle of the platform relative to the horizontal.
        """
        x, y, _ = self._config

        self._config = (x, y, alpha)
