import cv2
import json
import time
import requests
import sqlite3
import os
from ultralytics import YOLO
import paho.mqtt.client as mqtt

# Configuración
MQTT_HOST = "mosquitto"
TOPIC_TELEMETRIA = "aegis/telemetria/vision"
TOPIC_EMERGENCIA = "aegis/critico/emergencia"
OLLAMA_URL = "http://host.docker.internal:11434/api/generate"
DB_PATH = "/app/data/aegis_industrial.db"

# --- Lógica de Base de Datos ---
def inicializar_db():
    try:
        # CORRECCIÓN VITAL: Crea la carpeta si no existe antes de conectar
        directorio = os.path.dirname(DB_PATH)
        if not os.path.exists(directorio):
            os.makedirs(directorio, exist_ok=True)
            print(f"Directorio creado: {directorio}")

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS historial_fallos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                piezas_detectadas INTEGER,
                diagnostico_ia TEXT
            )
        ''')
        conn.commit()
        conn.close()
        print("Base de datos inicializada correctamente.")
    except Exception as e:
        print(f"Error inicializando la base de datos: {e}")

def registrar_evento(piezas, diagnostico):
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('INSERT INTO historial_fallos (piezas_detectadas, diagnostico_ia) VALUES (?, ?)', 
                       (piezas, diagnostico))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Error al registrar evento en DB: {e}")

# --- Lógica de IA y Proceso ---
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1, "Aegis_AI_Core")

def consultar_diagnostico_ia(conteo):
    prompt = f"Actúa como experto en mantenimiento industrial. La cámara detectó solo {conteo} piezas. Dame una causa técnica de 10 palabras."
    try:
        r = requests.post(OLLAMA_URL, json={
            "model": "deepseek-coder-v2:16b-lite-instruct-q4_0", 
            "prompt": prompt, "stream": False
        }, timeout=5)
        return r.json().get('response', 'Revisar sensor óptico.')
    except:
        return "Ollama fuera de línea."

def procesar_inspeccion():
    inicializar_db() # Llamada segura ahora con os.makedirs
    
    print("Conectando con Mosquitto...")
    conectado = False
    while not conectado:
        try:
            client.connect(MQTT_HOST, 1883, 60)
            conectado = True
            print("Conexión MQTT exitosa.")
        except:
            time.sleep(2)

    client.loop_start()
    model = YOLO('models/yolov8n.pt')
    cap = cv2.VideoCapture('bolt-detection.mp4')
    
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            continue

        results = model(frame, verbose=False)
        piezas = len(results[0].boxes)
        
        if piezas < 2:
            diagnostico = consultar_diagnostico_ia(piezas)
            registrar_evento(piezas, diagnostico)
            
            msg = {"event": "FALLA", "piezas": piezas, "diagnostico": diagnostico, "ts": time.time()}
            client.publish(TOPIC_EMERGENCIA, json.dumps(msg), qos=2)
            print(f"Evento registrado: {diagnostico}")
        else:
            payload = {"status": "OK", "piezas": piezas, "ts": time.time()}
            client.publish(TOPIC_TELEMETRIA, json.dumps(payload), qos=0)

        time.sleep(1)
    cap.release()

if __name__ == "__main__":
    procesar_inspeccion()