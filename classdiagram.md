# Lab 3 – Class Diagram

This diagram shows the structure and relationships between all modules in the Lab 3 project.

```mermaid
classDiagram
direction TB

class Main {
  +main() void
  note for Main "Entry point — runs the program loop.\nInitializes hardware, reads heading, controls LED."
}

class Compass {
  - icm: ICM20948
  - decl_deg: float
  - mag_offsets: (float,float,float)?
  +data_ready: bool
  +read_data() float
  +compute_heading(ax,ay,az,mx,my,mz, decl_deg=0.0, mag_offsets=None) float
  +is_facing_north(heading, tol=15.0, eps=1e-9) bool
  -_shortest_angle_deg(heading, ref) float
  note for Compass "Encapsulates ICM-20948 logic.\nComputes tilt-compensated magnetic heading."
}

class LED {
  -pin: int
  -active_high: bool
  -state: bool
  -_apply() void
  +on() void
  +off() void
  +deinit() void
  note for LED "Wraps RPi.GPIO control for LED output.\nUsed for visual indication of 'facing north'."
}

class Hardware {
  <<dataclass>>
  +compass: Compass
  +led: LED
  note for Hardware "Groups all hardware devices into one object.\nReturned by bsp.bootstrap()."
}

class BSP {
  +_apply_icm_config(compass: Compass, cfg: CFG) void
  +bootstrap(cfg: CFG) Hardware
  note for BSP "Initializes sensors and applies configuration.\nLocated in hardware/bsp.py."
}

class CFG {
  <<SimpleNamespace>>
  +GPIO_MODE: "BCM"
  +LED_PIN: 25
  +LED_ACTIVE_HIGH: bool
  +DECLINATION_DEG: float
  +MAG_OFFSETS: (float,float,float)?
  +MAG_RATE_HZ: int
  +ACCEL_RANGE_G: int
  +GYRO_RANGE_DPS: int
  +ACCEL_RATE_HZ: float
  +GYRO_RATE_HZ: float
  note for CFG "Configuration parameters for the system.\nDefined in config.py."
}

class Tests {
  note for Tests "pytest-based verification of Compass behavior.\nLocated in tests.py."
}

%% Relationships
Main --> BSP : calls bootstrap(cfg)
BSP ..> Compass : instantiates
BSP ..> LED : instantiates
BSP ..> Hardware : returns
Hardware *-- Compass
Hardware *-- LED
Compass ..> board.I2C : uses
Compass ..> adafruit_icm20x.ICM20948 : uses
LED ..> RPi.GPIO : uses
CFG <.. BSP : provides settings
CFG <.. Compass : provides declination/mag_offsets
Tests ..> Compass : imports and tests methods
Tests ..> LED : optional testing

%% Folder organization
note for BSP "Module path: hardware/bsp.py"
note for Compass "Module path: compass.py"
note for LED "Module path: led.py"
note for CFG "Module path: config.py"
note for Tests "Module path: tests.py"
note for Main "Module path: main.py"
