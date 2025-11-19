#!/usr/bin/env python3
"""
Script de prueba para todos los sensores del proyecto
Proyecto Bienestar - Versión Final
"""

import time
import board
import busio
import digitalio
import adafruit_dht
from adafruit_ads1x15.ads1115 import ADS1115
from adafruit_ads1x15.analog_in import AnalogIn
import RPi.GPIO as GPIO

# ============================================
# CONFIGURACIÓN DE PINES
# ============================================
PIN_DHT11 = 23
PIN_MIC = 16
PIN_PIR = 24
PIN_BOTON = 21
PIN_MQ135 = 26  # MQ-135 digital

# Display ST7789 (SPI)
PIN_DISPLAY_SCL = 11   # SCLK
PIN_DISPLAY_SDA = 10  # MOSI
PIN_DISPLAY_RST = 22
PIN_DISPLAY_DC = 27
PIN_DISPLAY_CS = 8

# ADS1115 en I2C (GPIO 2, 3) - Solo LDR en A0

# ============================================
# SETUP GPIO
# ============================================
GPIO.setwarnings(False)
GPIO.setmode(GPIO.BCM)

# ============================================
# FUNCIONES DE PRUEBA
# ============================================

def test_dht11():
    """Prueba sensor DHT11"""
    print("\n" + "="*50)
    print("🌡️  PRUEBA DHT11 (Temperatura/Humedad)")
    print("="*50)
    print(f"GPIO: {PIN_DHT11}")
    print("Leyendo 5 veces...")
    
    try:
        dht = adafruit_dht.DHT11(board.D23, use_pulseio=False)
        
        exitos = 0
        for i in range(5):
            try:
                temp = dht.temperature
                hum = dht.humidity
                
                if temp is not None and hum is not None:
                    print(f"  [{i+1}] ✓ Temp: {temp:.1f}°C  Humedad: {hum:.1f}%")
                    exitos += 1
                else:
                    print(f"  [{i+1}] ✗ Lectura None")
                    
            except RuntimeError as e:
                print(f"  [{i+1}] ⚠ Error: {e.args[0]}")
            
            time.sleep(2)
        
        dht.exit()
        
        if exitos > 0:
            print(f"\n✅ DHT11 OK ({exitos}/5 lecturas exitosas)")
        else:
            print("\n❌ DHT11 FALLA - Revisa conexión")
        
    except Exception as e:
        print(f"❌ Error DHT11: {e}")
        import traceback
        traceback.print_exc()

def test_ldr():
    """Prueba LDR (Fotoresistencia) con ADS1115"""
    print("\n" + "="*50)
    print("💡 PRUEBA LDR (Fotoresistencia)")
    print("="*50)
    print("Conexión: ADS1115 Canal A0")
    print("I2C: GPIO 2 (SDA), GPIO 3 (SCL)")
    
    try:
        # Inicializar I2C y ADS1115
        i2c = board.I2C()
        ads = ADS1115(i2c)
        
        # Canal 0 - LDR
        chan0 = AnalogIn(ads, 0)
        
        print("\nLeyendo LDR 10 veces...")
        print("Tapa/destapa el sensor con la mano para ver cambios\n")
        
        for i in range(10):
            ldr_value = chan0.value
            ldr_voltage = chan0.voltage
            
            # Determinar nivel de luz
            if ldr_voltage < 0.5:
                nivel = "🌑 MUY OSCURO"
                barra = "█" * 1
            elif ldr_voltage < 1.0:
                nivel = "🌘 OSCURO"
                barra = "█" * 3
            elif ldr_voltage < 2.0:
                nivel = "☁️  NORMAL"
                barra = "█" * 6
            else:
                nivel = "☀️  MUY LUMINOSO"
                barra = "█" * 10
            
            print(f"[{i+1:2d}] {ldr_value:5d} | {ldr_voltage:.3f}V | {barra:10s} | {nivel}")
            time.sleep(1)
        
        print("\n✅ LDR OK")
        
    except Exception as e:
        print(f"❌ Error LDR/ADS1115: {e}")
        import traceback
        traceback.print_exc()

def test_mq135():
    """Test MQ-135 en modo digital (GPIO 26)"""
    print("\n" + "="*50)
    print("🌫️  PRUEBA MQ-135 DIGITAL (Sensor Gas/CO2)")
    print("="*50)
    print(f"GPIO: {PIN_MQ135} (Salida Digital D0)")
    
    print("\n💡 INFORMACIÓN:")
    print("  - Salida digital: HIGH cuando detecta gas")
    print("  - Umbral ajustable con potenciómetro en el sensor")
    print("  - Girar potenciómetro para cambiar sensibilidad")
    
    print("\n⚠️  IMPORTANTE:")
    print("  - MQ-135 debe estar conectado a 5V")
    print("  - Necesita 2-3 minutos para calentar")
    print("  - Primera vez: 24-48 horas de calentamiento")
    
    print("\n🧪 PRUEBA:")
    print("  Acerca algo con olor/gas al sensor:")
    print("  - Alcohol")
    print("  - Perfume")
    print("  - Encendedor (SIN encender)")
    print("  - Tu aliento\n")
    
    try:
        GPIO.setup(PIN_MQ135, GPIO.IN)
        
        print("Leyendo durante 30 segundos...\n")
        
        detecciones = 0
        tiempo_total = 30
        
        for i in range(tiempo_total):
            estado = GPIO.input(PIN_MQ135)
            
            if estado:
                print(f"  [{i+1:2d}] 🔴 GAS DETECTADO (señal HIGH)")
                detecciones += 1
            else:
                print(f"  [{i+1:2d}] 🟢 Aire normal (señal LOW)")
            
            time.sleep(1)
        
        print(f"\n📊 Detecciones: {detecciones}/{tiempo_total}")
        
        if detecciones == 0:
            print("\n⚠️  No se detectó gas. Posibles causas:")
            print("  1. Sensor aún no ha calentado (espera 2-3 min)")
            print("  2. Umbral muy alto (ajusta potenciómetro)")
            print("  3. No hay suficiente gas cerca del sensor")
            print("  4. Sensor no está conectado a 5V")
        elif detecciones == tiempo_total:
            print("\n⚠️  Siempre detecta gas. Posibles causas:")
            print("  1. Umbral muy bajo (ajusta potenciómetro)")
            print("  2. Ambiente con mucho gas/contaminación")
            print("  3. Sensor aún calentando")
        else:
            print("\n✅ Sensor funcionando correctamente")
        
        print("\n💡 TIP: Ajusta el potenciómetro en el módulo MQ-135:")
        print("  - Girar derecha → Más sensible (detecta más fácil)")
        print("  - Girar izquierda → Menos sensible")
        
        print("\n✅ Prueba MQ-135 completada")
        
    except Exception as e:
        print(f"❌ Error MQ-135: {e}")
        import traceback
        traceback.print_exc()

def test_pir():
    """Prueba sensor PIR (movimiento)"""
    print("\n" + "="*50)
    print("🚶 PRUEBA PIR (Movimiento)")
    print("="*50)
    print(f"GPIO: {PIN_PIR}")
    
    print("\n💡 TIP: Ajusta los potenciómetros amarillos del sensor:")
    print("  - Sx (superior): Sensibilidad - mitad del recorrido")
    print("  - Tx (inferior): Tiempo - mínimo (todo a la izquierda)")
    
    print("\nMuévete frente al sensor...")
    print("Prueba durante 20 segundos\n")
    
    try:
        GPIO.setup(PIN_PIR, GPIO.IN)
        
        detecciones = 0
        for i in range(20):
            estado = GPIO.input(PIN_PIR)
            if estado:
                print(f"  [{i+1:2d}] 🔴 MOVIMIENTO DETECTADO")
                detecciones += 1
            else:
                print(f"  [{i+1:2d}] ⚫ Sin movimiento")
            
            time.sleep(1)
        
        print(f"\n📊 Detecciones: {detecciones}/20")
        
        if detecciones > 0:
            print("✅ PIR OK")
        else:
            print("⚠️  No se detectó movimiento - Muévete frente al sensor")
        
    except KeyboardInterrupt:
        print("\n⏹️  Prueba interrumpida")
    except Exception as e:
        print(f"❌ Error PIR: {e}")

def test_microfono():
    """Prueba micrófono digital"""
    print("\n" + "="*50)
    print("🎤 PRUEBA MICRÓFONO")
    print("="*50)
    print(f"GPIO: {PIN_MIC}")
    print("Detección digital (HIGH/LOW)")
    print("\nHaz ruido cerca del micrófono:")
    print("  - Aplaude")
    print("  - Habla fuerte")
    print("  - Toca la mesa")
    print("\nLeyendo 15 segundos...\n")
    
    try:
        GPIO.setup(PIN_MIC, GPIO.IN)
        
        detecciones = 0
        
        for i in range(15):
            estado = GPIO.input(PIN_MIC)
            if estado:
                print(f"  [{i+1:2d}] 🔊 SONIDO DETECTADO")
                detecciones += 1
            else:
                print(f"  [{i+1:2d}] 🔇 Silencio")
            
            time.sleep(1)
        
        print(f"\n📊 Detecciones: {detecciones}/15")
        
        if detecciones > 0:
            print("✅ Micrófono OK")
        else:
            print("⚠️  No se detectó sonido - Haz ruido cerca del sensor")
        
    except Exception as e:
        print(f"❌ Error Micrófono: {e}")

def test_boton():
    """Prueba botón"""
    print("\n" + "="*50)
    print("🔘 PRUEBA BOTÓN")
    print("="*50)
    print(f"GPIO: {PIN_BOTON}")
    print("Presiona el botón varias veces...")
    print("Se probará por 10 segundos\n")
    
    try:
        GPIO.setup(PIN_BOTON, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)
        
        presses = 0
        estado_anterior = False
        
        for i in range(100):  # 10 segundos (100 x 0.1s)
            estado = GPIO.input(PIN_BOTON)
            
            # Detectar flanco de subida (presionado)
            if estado and not estado_anterior:
                presses += 1
                print(f"  ✓ Botón presionado #{presses}")
            
            estado_anterior = estado
            time.sleep(0.1)
        
        print(f"\n📊 Total presiones: {presses}")
        
        if presses > 0:
            print("✅ Botón OK")
        else:
            print("⚠️  No se detectaron presiones - Presiona el botón")
        
    except Exception as e:
        print(f"❌ Error Botón: {e}")

def test_display():
    """Prueba display ST7789"""
    print("\n" + "="*50)
    print("📺 PRUEBA DISPLAY ST7789")
    print("="*50)
    print(f"Pines:")
    print(f"  SCL (SCLK): GPIO {PIN_DISPLAY_SCL}")
    print(f"  SDA (MOSI): GPIO {PIN_DISPLAY_SDA}")
    print(f"  RST: GPIO {PIN_DISPLAY_RST}")
    print(f"  DC:  GPIO {PIN_DISPLAY_DC}")
    print(f"  CS:  GPIO {PIN_DISPLAY_CS}")
    
    try:
        import digitalio
        import board
        from adafruit_rgb_display import st7789
        from adafruit_rgb_display.rgb import color565
        
        print("\nInicializando display...")
        
        # Configurar SPI
        spi = board.SPI()
        
        # Configurar pines
        cs = digitalio.DigitalInOut(board.D8)
        dc = digitalio.DigitalInOut(board.D27)
        rst = digitalio.DigitalInOut(board.D22)
        
        # Inicializar display (240x240)
        display = st7789.ST7789(
            spi,
            height=240,
            width=240,
            x_offset=0,
            y_offset=0,
            cs=cs,
            dc=dc,
            rst=rst,
            baudrate=24000000
        )
        
        # Llenar pantalla con colores
        print("Llenando pantalla con colores...\n")
        
        print("  🔴 Rojo...")
        display.fill(color565(255, 0, 0))
        time.sleep(1)
        
        print("  🟢 Verde...")
        display.fill(color565(0, 255, 0))
        time.sleep(1)
        
        print("  🔵 Azul...")
        display.fill(color565(0, 0, 255))
        time.sleep(1)
        
        print("  ⚪ Blanco...")
        display.fill(color565(255, 255, 255))
        time.sleep(1)
        
        print("  ⚫ Negro...")
        display.fill(color565(0, 0, 0))
        
        print("\n✅ Display OK")
        
    except ImportError:
        print("\n⚠️  Librería no instalada:")
        print("  pip install adafruit-circuitpython-rgb-display")
    except Exception as e:
        print(f"\n❌ Error Display: {e}")
        import traceback
        traceback.print_exc()

def test_todos():
    """Prueba rápida de todos los sensores"""
    print("\n" + "="*50)
    print("🔍 PRUEBA RÁPIDA DE TODOS LOS SENSORES")
    print("="*50)
    
    resultados = []
    
    # DHT11
    print("\n1. DHT11...", end=" ", flush=True)
    try:
        dht = adafruit_dht.DHT11(board.D23, use_pulseio=False)
        temp = dht.temperature
        hum = dht.humidity
        if temp and hum:
            print(f"✓ {temp}°C, {hum}%")
            resultados.append(("DHT11", True))
        else:
            print("✗ Sin lectura")
            resultados.append(("DHT11", False))
        dht.exit()
    except:
        print("✗ Error")
        resultados.append(("DHT11", False))
    
    time.sleep(1)
    
    # LDR
    print("2. LDR (ADS1115)...", end=" ", flush=True)
    try:
        i2c = board.I2C()
        ads = ADS1115(i2c)
        chan0 = AnalogIn(ads, 0)
        print(f"✓ {chan0.voltage:.2f}V")
        resultados.append(("LDR", True))
    except:
        print("✗ Error")
        resultados.append(("LDR", False))
    
    # MQ-135 Digital
    print("3. MQ-135 Digital...", end=" ", flush=True)
    try:
        GPIO.setup(PIN_MQ135, GPIO.IN)
        estado_mq = GPIO.input(PIN_MQ135)
        print(f"✓ Estado={'GAS' if estado_mq else 'NORMAL'}")
        resultados.append(("MQ-135", True))
    except:
        print("✗ Error")
        resultados.append(("MQ-135", False))
    
    # PIR
    print("4. PIR...", end=" ", flush=True)
    try:
        GPIO.setup(PIN_PIR, GPIO.IN)
        estado_pir = GPIO.input(PIN_PIR)
        print(f"✓ Estado={'DETECTA' if estado_pir else 'REPOSO'}")
        resultados.append(("PIR", True))
    except:
        print("✗ Error")
        resultados.append(("PIR", False))
    
    # Micrófono
    print("5. Micrófono...", end=" ", flush=True)
    try:
        GPIO.setup(PIN_MIC, GPIO.IN)
        estado_mic = GPIO.input(PIN_MIC)
        print(f"✓ Estado={'SONIDO' if estado_mic else 'SILENCIO'}")
        resultados.append(("Micrófono", True))
    except:
        print("✗ Error")
        resultados.append(("Micrófono", False))
    
    # Botón
    print("6. Botón...", end=" ", flush=True)
    try:
        GPIO.setup(PIN_BOTON, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)
        estado_btn = GPIO.input(PIN_BOTON)
        print(f"✓ Estado={'PRESIONADO' if estado_btn else 'SUELTO'}")
        resultados.append(("Botón", True))
    except:
        print("✗ Error")
        resultados.append(("Botón", False))
    
    # Resumen
    print("\n" + "="*50)
    print("📊 RESUMEN")
    print("="*50)
    
    funcionales = sum(1 for _, ok in resultados if ok)
    total = len(resultados)
    
    for nombre, ok in resultados:
        estado = "✅" if ok else "❌"
        print(f"  {estado} {nombre}")
    
    print(f"\n🎯 Resultado: {funcionales}/{total} sensores funcionando")
    
    if funcionales == total:
        print("✅ Todos los sensores OK")
    else:
        print("⚠️  Algunos sensores tienen problemas")

# ============================================
# MENÚ PRINCIPAL
# ============================================

def menu():
    """Menú interactivo"""
    while True:
        print("\n" + "="*50)
        print("🧪 PRUEBA DE SENSORES - PROYECTO BIENESTAR")
        print("="*50)
        print("\n[1] Probar DHT11 (Temperatura/Humedad)")
        print("[2] Probar LDR (Fotoresistencia)")
        print("[3] Probar MQ-135 Digital (Gas/CO2)")
        print("[4] Probar PIR (Movimiento)")
        print("[5] Probar Micrófono")
        print("[6] Probar Botón")
        print("[7] Probar Display ST7789")
        print("[8] Prueba rápida (todos)")
        print("[0] Salir")
        print("\n" + "="*50)
        
        try:
            opcion = input("\nSelecciona opción: ").strip()
            
            if opcion == '1':
                test_dht11()
            elif opcion == '2':
                test_ldr()
            elif opcion == '3':
                test_mq135()
            elif opcion == '4':
                test_pir()
            elif opcion == '5':
                test_microfono()
            elif opcion == '6':
                test_boton()
            elif opcion == '7':
                test_display()
            elif opcion == '8':
                test_todos()
            elif opcion == '0':
                print("\n👋 Saliendo...")
                break
            else:
                print("\n❌ Opción inválida")
        
        except KeyboardInterrupt:
            print("\n\n👋 Saliendo...")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")

# ============================================
# MAIN
# ============================================

if __name__ == '__main__':
    try:
        print("\n" + "="*60)
        print("🚀 SISTEMA DE PRUEBA DE SENSORES")
        print("   Proyecto: Monitoreo de Bienestar")
        print("="*60)
        
        print("\n📌 Configuración de Hardware:")
        print(f"   • DHT11 (Temp/Hum):  GPIO {PIN_DHT11}")
        print(f"   • PIR (Movimiento):  GPIO {PIN_PIR}")
        print(f"   • Micrófono:         GPIO {PIN_MIC}")
        print(f"   • Botón:             GPIO {PIN_BOTON}")
        print(f"   • MQ-135 (Gas):      GPIO {PIN_MQ135}")
        print(f"   • ADS1115 (LDR):     I2C (GPIO 2, 3)")
        print(f"   • Display ST7789:    SPI (GPIO 8, 9, 10, 22, 27)")
        
        print("\n💡 Consejos:")
        print("   - Ejecuta pruebas individuales primero")
        print("   - Luego usa la opción [8] para probar todos")
        print("   - Presiona Ctrl+C para interrumpir cualquier prueba")
        
        menu()
        
    except KeyboardInterrupt:
        print("\n\n👋 Programa interrumpido por usuario")
    except Exception as e:
        print(f"\n❌ Error fatal: {e}")
        import traceback
        traceback.print_exc()
    finally:
        print("\n🧹 Limpiando GPIO...")
        GPIO.cleanup()
        print("✅ Limpieza completada")
        print("\n¡Hasta pronto! 👋\n")
