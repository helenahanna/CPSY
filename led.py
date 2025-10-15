import RPi.GPIO as GPIO
import time

class LED:
    def __init__(self, pin=22, active_high=True, mode=GPIO.BOARD):
        self.pin = pin
        self.active_high = active_high
        GPIO.setmode(mode)
        GPIO.setup(self.pin, GPIO.OUT, initial=GPIO.LOW if active_high else GPIO.HIGH)
        self.state = False  # LED is initially off

    def _apply(self):
         if self.active_high:
             GPIO.output(self.pin, GPIO.HIGH if self.state else GPIO.LOW)
         else:
             GPIO.output(self.pin, GPIO.LOW if self.state else GPIO.HIGH)
    
    def on(self):
        self.state = True
        self._apply()


    def off(self):
        self.state = False
        self._apply()   

    def deinit(self): # Clean up just this pin
        GPIO.cleanup(self.pin)
