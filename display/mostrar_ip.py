#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import socket
import time
from luma.core.interface.serial import spi
from luma.core.render import canvas
from luma.lcd.device import st7789
from PIL import ImageFont

# Configuracion de pines
PIN_DC = 27
PIN_RST = 22

def obtener_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "No conectado"

# Configurar el display
serial = spi(port=0, device=0, gpio_DC=PIN_DC, gpio_RST=PIN_RST)
device = st7789(serial, width=240, height=240, rotate=0)

# Cargar fuente mas grande (sin tilde para evitar problemas)
font_grande = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 24)
font_ip = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)

# Obtener IP
ip_address = obtener_ip()
print(f"Mostrando IP en display: {ip_address}")

# Mantener el display encendido con la IP
try:
    while True:
        with canvas(device) as draw:
            draw.text((30, 80), "Raspberry Pi", fill="blue", font=font_grande)
            draw.text((30, 120), f"IP:", fill="green", font=font_ip)
            draw.text((30, 150), ip_address, fill="red", font=font_ip)
        
        time.sleep(1)

except KeyboardInterrupt:
    print("\nSaliendo...")
    # Limpiar pantalla
    with canvas(device) as draw:
        draw.rectangle(device.bounding_box, outline="black", fill="black")