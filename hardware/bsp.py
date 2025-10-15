# hardware/bsp.py
import RPi.GPIO as GPIO

GPIO.setwarnings(False)

m = GPIO.getmode()
if m is None:
    GPIO.setmode(GPIO.BOARD)
elif m != GPIO.BOARD:
    # Early in startup, safe to reset once
    print(f"[bsp] GPIO mode was {m} (11=BCM, 10=BOARD); resetting to BOARD")
    GPIO.cleanup()
    GPIO.setmode(GPIO.BOARD)



from dataclasses import dataclass
import time
import RPi.GPIO as GPIO

from config import CFG
from compass import Compass
from led import LED

@dataclass
class Hardware:
    compass: Compass
    led: LED

def _apply_icm_config(compass: Compass, cfg):
    try:
        from adafruit_icm20x import MagDataRate
        rate_map = {10: MagDataRate.RATE_10HZ, 50: MagDataRate.RATE_50HZ, 100: MagDataRate.RATE_100HZ}
        compass.icm.magnetometer_data_rate = rate_map.get(CFG.MAG_RATE_HZ, MagDataRate.RATE_50HZ)
    except Exception:
        pass
    try:
        from adafruit_icm20x import AccelRange
        ar = {2: AccelRange.RANGE_2G, 4: AccelRange.RANGE_4G, 8: AccelRange.RANGE_8G, 16: AccelRange.RANGE_16G}
        compass.icm.accelerometer_range = ar.get(CFG.ACCEL_RANGE_G, AccelRange.RANGE_4G)
    except Exception:
        pass
    try:
        from adafruit_icm20x import GyroRange
        gr = {250: GyroRange.RANGE_250_DPS, 500: GyroRange.RANGE_500_DPS,
              1000: GyroRange.RANGE_1000_DPS, 2000: GyroRange.RANGE_2000_DPS}
        compass.icm.gyro_range = gr.get(CFG.GYRO_RANGE_DPS, GyroRange.RANGE_500_DPS)
    except Exception:
        pass
    try:
        compass.icm.accelerometer_data_rate = float(CFG.ACCEL_RATE_HZ)
        compass.icm.gyro_data_rate = float(CFG.GYRO_RATE_HZ)
    except Exception:
        pass
    try:
        from adafruit_icm20x import AccelDLPFFreq, GyroDLPFFreq
        compass.icm.accel_dlpf_cutoff = AccelDLPFFreq.DLPF_45_9HZ
        compass.icm.gyro_dlpf_cutoff  = GyroDLPFFreq.DLPF_41HZ
    except Exception:
        pass
    time.sleep(0.2)



def bootstrap(cfg=CFG) -> Hardware:
    """
    Initialize all hardware components.
    Enforces BOARD GPIO mode and sets up Compass + LED.
    """
    # Enforce BOARD numbering
    if cfg.GPIO_MODE.upper() != "BOARD":
        raise ValueError("Only BOARD numbering is supported. Set GPIO_MODE='BOARD' in config.py")
    
    if GPIO.getmode() != GPIO.BOARD:
        print("This is the current mode: ", GPIO.getmode())
        raise RuntimeError("GPIO mode was changed after initial setup; expected BOARD mode.")
    
    # Initialize compass
    comp = Compass(decl_deg=cfg.DECLINATION_DEG, mag_offsets=cfg.MAG_OFFSETS)
    _apply_icm_config(comp, cfg)

    # Initialize LED
    led = LED(pin=cfg.LED_PIN, active_high=cfg.LED_ACTIVE_HIGH)

    return Hardware(compass=comp, led=led)
