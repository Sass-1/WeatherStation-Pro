# =====================================================
# Bibliotheque Servo SG90 - Calibration Wokwi
# =====================================================

from machine import Pin, PWM


class Servo:
    def __init__(self, pin):
        self.pwm = PWM(Pin(pin))
        self.pwm.freq(50)   # 50 Hz pour servomoteur standard
        
        # Calibration optimisee pour Wokwi :
        # Plage elargie pour bien voir le mouvement complet
        # 0   degres = ~2.5% duty cycle
        # 180 degres = ~12.5% duty cycle
        # Sur un duty_u16 (echelle 0 a 65535) :
        self.min_duty = 1600   # ~2.4% (0 degres)
        self.max_duty = 8200   # ~12.5% (180 degres)
    
    def move(self, angle):
        """Deplace le servo a l'angle souhaite (0 a 180 degres)"""
        if angle < 0:
            angle = 0
        elif angle > 180:
            angle = 180
        
        duty = int(self.min_duty + (self.max_duty - self.min_duty) * angle / 180)
        self.pwm.duty_u16(duty)
    
    def stop(self):
        """Coupe le signal PWM"""
        self.pwm.duty_u16(0)