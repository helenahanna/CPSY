# pyright: reportMissingImports=false

import time
import math
import board
import adafruit_icm20x
from typing import Optional, Tuple

"""
1. Initializes the ICM20948 sensor.
2. Reads the magnetometer data.
3. Computes the compass heading in degrees.
4. Determines if the heading is within a specified tolerance of magnetic north.
"""

class Compass:
    def __init__(self, decl_deg: float = 0.0, mag_offsets=None):
        # Initialize ICM20948 sensor
        i2c = board.I2C()  # uses board.SCL and board.SDA
        self.icm = adafruit_icm20x.ICM20948(i2c)
        time.sleep(0.2)
        self.decl_deg = decl_deg
        self.mag_offsets = mag_offsets

    @property
    def data_ready(self) -> bool:
        # Always read the live flag
        return bool(self.icm.data_ready)

    @staticmethod
    def compute_heading( 
                        ax: float, ay: float, az: float,
                        mx: float, my: float, mz: float,
                        decl_deg: float = 0.0, mag_offsets: Optional[Tuple[float,float,float]] = None
        ) -> float:

        """
        Magnetic heading with tilt compensation.

        ax,ay,az: acceleration (m/s^2)
        mx,my,mz: magnetic (µT)
        """

        mz = -mz  # sensor axis is flipped
        # Roll & pitch from accelerometer
        roll  = math.atan2(ay, az)
        #denom = math.hypot(ay, az)
        #if denom < 1e-9: denom = 1e-9
        pitch = math.atan2(-ax, math.sqrt(ay*ay + az*az))
        
        # Rotate mag into horizontal plane

        Xhorizontal = mx*math.cos(pitch) + mz*math.sin(pitch)
        Yhorizontal = mx*math.sin(roll)*math.sin(pitch) + my*math.cos(roll) - mz*math.sin(roll)*math.cos(pitch)

        heading = math.degrees(math.atan2(-Yhorizontal, Xhorizontal)) + decl_deg

        return (heading + 360.0) % 360.0
        
    
    def read_data(self) -> float:
        # Read magnetometer data
        ax, ay, az = self.icm.acceleration
        print(ax, ay, az)
        mx, my, mz = self.icm.magnetic
        print(mx, my, mz)
        heading = math.degrees(math.atan2(my, mx))
        if heading < 0:
            heading += 360.0
        print("Horizontal heading: ", heading)
        # Compute and return heading in degrees
        return self.compute_heading(ax, ay, az, mx, my, mz, self.decl_deg, self.mag_offsets)
    
    @staticmethod
    def _shortest_angle_deg(heading: float, ref: float) -> float:
        return (ref - heading + 180.0) % 360.0 - 180.0
    
    @staticmethod
    def is_facing_north(heading: float, tol: float = 15.0, eps: float = 1e-9) -> bool:
        err = abs(Compass._shortest_angle_deg(heading, 0.0))
        return err <= tol + eps
    

    


