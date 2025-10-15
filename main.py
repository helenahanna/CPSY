import time
from hardware.bsp import bootstrap
from config import CFG

def main():
    hw = bootstrap(CFG)
    try:
        while True:
            if hw.compass.data_ready:
                heading = hw.compass.read_data()
                print(f"Heading: {heading:6.2f}°")
                if hw.compass.is_facing_north(heading):
                    hw.led.on()
                    print("Facing North -> LED ON")
                else:
                    hw.led.off()
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\nExiting...")
    finally:
        try: hw.led.off()
        except: pass
        try: hw.led.deinit()
        except: pass
        print("Cleanup done.")

if __name__ == "__main__":
    main()
