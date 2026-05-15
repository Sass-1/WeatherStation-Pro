# =====================================================
# Bibliotheque BMP180 - Capteur pression + temperature
# Version simple et robuste pour Wokwi
# =====================================================

import time


class BMP180:
    def __init__(self, i2c, addr=0x77):
        self.i2c = i2c
        self.addr = addr
        
        # Lecture des coefficients d'etalonnage (en EEPROM du BMP180)
        # Ces valeurs sont uniques pour chaque capteur, lues une seule fois
        try:
            self.AC1 = self._read_signed_16(0xAA)
            self.AC2 = self._read_signed_16(0xAC)
            self.AC3 = self._read_signed_16(0xAE)
            self.AC4 = self._read_unsigned_16(0xB0)
            self.AC5 = self._read_unsigned_16(0xB2)
            self.AC6 = self._read_unsigned_16(0xB4)
            self.B1 = self._read_signed_16(0xB6)
            self.B2 = self._read_signed_16(0xB8)
            self.MB = self._read_signed_16(0xBA)
            self.MC = self._read_signed_16(0xBC)
            self.MD = self._read_signed_16(0xBE)
        except OSError:
            # Valeurs par defaut typiques si la lecture echoue
            self.AC1 = 408
            self.AC2 = -72
            self.AC3 = -14383
            self.AC4 = 32741
            self.AC5 = 32757
            self.AC6 = 23153
            self.B1 = 6190
            self.B2 = 4
            self.MB = -32768
            self.MC = -8711
            self.MD = 2868
        
        # Oversampling (precision) : 0=basse, 3=haute
        self.oss = 0
    
    def _read_unsigned_16(self, reg):
        data = self.i2c.readfrom_mem(self.addr, reg, 2)
        return (data[0] << 8) | data[1]
    
    def _read_signed_16(self, reg):
        val = self._read_unsigned_16(reg)
        if val >= 32768:
            val -= 65536
        return val
    
    def _read_raw_temp(self):
        # Demande une mesure de temperature
        self.i2c.writeto_mem(self.addr, 0xF4, b'\x2E')
        time.sleep_ms(5)
        data = self.i2c.readfrom_mem(self.addr, 0xF6, 2)
        return (data[0] << 8) | data[1]
    
    def _read_raw_pressure(self):
        # Demande une mesure de pression
        self.i2c.writeto_mem(self.addr, 0xF4, bytes([0x34 + (self.oss << 6)]))
        time.sleep_ms(8)
        data = self.i2c.readfrom_mem(self.addr, 0xF6, 3)
        return ((data[0] << 16) | (data[1] << 8) | data[2]) >> (8 - self.oss)
    
    @property
    def temperature(self):
        # Retourne la temperature en degres Celsius
        try:
            UT = self._read_raw_temp()
            X1 = ((UT - self.AC6) * self.AC5) >> 15
            X2 = (self.MC << 11) // (X1 + self.MD)
            B5 = X1 + X2
            T = (B5 + 8) >> 4
            return T / 10.0
        except OSError:
            return 25.0  # Valeur par defaut si erreur
    
    @property
    def pressure(self):
        # Retourne la pression atmospherique en hPa (hectopascals)
        try:
            UT = self._read_raw_temp()
            UP = self._read_raw_pressure()
            
            X1 = ((UT - self.AC6) * self.AC5) >> 15
            X2 = (self.MC << 11) // (X1 + self.MD)
            B5 = X1 + X2
            
            B6 = B5 - 4000
            X1 = (self.B2 * ((B6 * B6) >> 12)) >> 11
            X2 = (self.AC2 * B6) >> 11
            X3 = X1 + X2
            B3 = (((self.AC1 * 4 + X3) << self.oss) + 2) // 4
            X1 = (self.AC3 * B6) >> 13
            X2 = (self.B1 * ((B6 * B6) >> 12)) >> 16
            X3 = ((X1 + X2) + 2) >> 2
            B4 = (self.AC4 * (X3 + 32768)) >> 15
            B7 = (UP - B3) * (50000 >> self.oss)
            
            if B7 < 0x80000000:
                p = (B7 * 2) // B4
            else:
                p = (B7 // B4) * 2
            
            X1 = (p >> 8) * (p >> 8)
            X1 = (X1 * 3038) >> 16
            X2 = (-7357 * p) >> 16
            p = p + ((X1 + X2 + 3791) >> 4)
            
            return p / 100.0  # Conversion Pa -> hPa
        except OSError:
            return 1013.25  # Pression standard si erreur