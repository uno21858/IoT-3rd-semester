from flask import Flask, render_template, request, redirect, url_for, jsonify
import RPi.GPIO as GPIO
from db_config import init_db_pool, insert_sensor_data, close_all_connections

# ============= CONFIGURACIÓN =============
LED_PIN = 24
USE_SENSOR = True  # Cambiar a True cuando funcione

# Configuración GPIO
GPIO.setwarnings(False)
GPIO.setmode(GPIO.BCM)
GPIO.setup(LED_PIN, GPIO.OUT)
GPIO.output(LED_PIN, GPIO.LOW)

# Inicializar sensor solo si está habilitado
dhtDevice = None
if USE_SENSOR:
    try:
        import board
        import adafruit_dht
        dhtDevice = adafruit_dht.DHT11(board.D4)
        print("[✓] Sensor DHT11 inicializado")
    except Exception as e:
        print(f"[✗] Error sensor: {e}")
        dhtDevice = None
else:
    print("[!] Sensor deshabilitado para pruebas")

app = Flask(__name__)

# ============= FUNCIONES =============
def read_sensor(save_to_db=False):
    """Lee datos del sensor DHT11"""
    if not USE_SENSOR or dhtDevice is None:
        return {
            'success': False,
            'error': 'Sensor deshabilitado',
            'temperature': 22.5,  # Datos fake para pruebas
            'humidity': 60.0
        }

    try:
        temperature = dhtDevice.temperature
        humidity = dhtDevice.humidity

        if temperature is None or humidity is None:
            return {
                'success': False,
                'error': 'Lectura inválida',
                'temperature': 0,
                'humidity': 0
            }

        # Guardar en la base de datos si se solicita
        if save_to_db and temperature is not None:
            try:
                insert_sensor_data(temperature, humidity)
                print(f"[DB] ✓ Temperatura {temperature}°C y Humedad {humidity}% guardadas")
            except Exception as db_error:
                print(f"[DB] ✗ Error al guardar: {db_error}")

        return {
            'success': True,
            'temperature': temperature,
            'humidity': humidity
        }
    except Exception as error:
        print(f"[ERROR] Sensor: {error}")
        return {
            'success': False,
            'error': str(error),
            'temperature': 0,
            'humidity': 0
        }

# ============= RUTAS =============
@app.route('/')
def index():
    """Página principal"""
    try:
        client_ip = request.remote_addr
        print(f"[→] Acceso desde: {client_ip}")

        # Leer estado LED
        led_state = GPIO.input(LED_PIN)
        print(f"[DEBUG] Estado LED: {led_state}")

        # Leer sensor (sin guardar en DB desde la página principal)
        sensor_data = read_sensor(save_to_db=False)
        print(f"[DEBUG] Sensor: {sensor_data}")

        # Renderizar template
        return render_template('index.html', led_state=led_state, sensor_data=sensor_data)

    except Exception as e:
        print(f"[ERROR] En index: {e}")
        import traceback
        traceback.print_exc()
        return f"<h1>Error: {e}</h1><pre>{traceback.format_exc()}</pre>"

@app.route('/led', methods=['POST'])
def control_led():
    """Control del LED"""
    try:
        action = request.form.get('action')
        print(f"[LED] Acción: {action}")

        if action == 'on':
            GPIO.output(LED_PIN, GPIO.HIGH)
            print("[LED] ✓ Encendido")
        elif action == 'off':
            GPIO.output(LED_PIN, GPIO.LOW)
            print("[LED] ✓ Apagado")

        return redirect(url_for('index'))

    except Exception as e:
        print(f"[ERROR] En control_led: {e}")
        return f"Error: {e}", 500

@app.route('/sensor')
def sensor_endpoint():
    """API endpoint para datos del sensor - GUARDA EN DB"""
    try:
        client_ip = request.remote_addr
        print(f"[SENSOR] Solicitud desde: {client_ip}")

        # Leer sensor Y guardar en la base de datos
        data = read_sensor(save_to_db=True)
        return jsonify(data)

    except Exception as e:
        print(f"[ERROR] En sensor_endpoint: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/test')
def test():
    """Ruta de prueba simple"""
    return "<h1>✓ Flask Funciona!</h1><p>Servidor OK</p>"

# ============= MAIN =============
if __name__ == '__main__':
    try:
        import socket

        # Inicializar la base de datos
        print("[DB] Inicializando conexión a PostgreSQL...")
        db_ok = init_db_pool()

        hostname = socket.gethostname()
        local_ip = socket.gethostbyname(hostname)

        print("\n" + "="*60)
        print(f"[✓] Servidor Flask iniciado")
        print(f"[→] IP Local: {local_ip}")
        print(f"[→] Acceso: http://{local_ip}:5000")
        print(f"[→] Test: http://{local_ip}:5000/test")
        print(f"[→] API Sensor: http://{local_ip}:5000/sensor (guarda en DB)")
        print(f"[!] Sensor: {'Habilitado' if USE_SENSOR else 'Deshabilitado'}")
        print(f"[!] Base de datos: {'Conectada' if db_ok else 'Error de conexión'}")
        print("="*60 + "\n")

        app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)

    except KeyboardInterrupt:
        print("\n[✓] Servidor detenido por usuario")

    except Exception as e:
        print(f"\n[✗] Error fatal: {e}")
        import traceback
        traceback.print_exc()

    finally:
        print("[→] Limpiando recursos...")

        # Cerrar conexiones a la base de datos
        try:
            close_all_connections()
        except:
            pass

        # Limpiar sensor
        if USE_SENSOR and dhtDevice is not None:
            try:
                dhtDevice.exit()
            except:
                pass

        # Limpiar GPIO
        GPIO.cleanup()
        print("[✓] Limpieza completada")
