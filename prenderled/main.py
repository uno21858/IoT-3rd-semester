from flask import Flask, render_template, request, redirect, url_for
import RPi.GPIO as GPIO

# Configuración del GPIO
LED_PIN = 24
GPIO.setwarnings(False)  # Desactivar advertencias
GPIO.setmode(GPIO.BCM)
GPIO.setup(LED_PIN, GPIO.OUT)
GPIO.output(LED_PIN, GPIO.LOW)  # Apagado al inicio

app = Flask(__name__)

@app.route('/')
def index():
    # Leer el estado real del GPIO
    led_state = GPIO.input(LED_PIN)
    print(f"[DEBUG] Mostrando página - Estado LED: {led_state}")
    return render_template('index.html', led_state=led_state)

@app.route('/led', methods=['POST'])
def control_led():
    action = request.form.get('action')

    print(f"[DEBUG] Acción recibida: {action}")

    if action == 'on':
        GPIO.output(LED_PIN, GPIO.HIGH)
        print("[DEBUG] LED encendido - GPIO.HIGH")
    elif action == 'off':
        GPIO.output(LED_PIN, GPIO.LOW)
        print("[DEBUG] LED apagado - GPIO.LOW")

    # Leer y mostrar el estado actual
    current_state = GPIO.input(LED_PIN)
    print(f"[DEBUG] Estado actual del LED: {current_state}")

    return redirect(url_for('index'))

if __name__ == '__main__':
    try:
        app.run(host='0.0.0.0', port=5000, debug=True)
    finally:
        GPIO.cleanup()
