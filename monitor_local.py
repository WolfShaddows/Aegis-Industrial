import paho.mqtt.client as mqtt
import json
import time

# Configuración - Conexión a localhost porque Docker mapea el puerto hacia afuera
BROKER = "localhost" 
TOPICS = [("aegis/telemetria/vision", 0), ("aegis/critico/emergencia", 2)]

def on_message(client, userdata, message):
    try:
        # Decodificar el JSON de forma segura
        data = json.loads(message.payload.decode())
        ts = time.strftime('%H:%M:%S', time.localtime(data.get('ts', time.time())))
        
        if message.topic == "aegis/critico/emergencia":
            # Usamos .get() para evitar el KeyError si falta alguna clave
            evento = data.get('event', 'ANOMALIA')
            piezas = data.get('piezas', 0)
            diagnostico = data.get('diagnostico', 'Analizando causa raíz...')
            
            print(f"\n" + "="*60)
            print(f"[!!!] {ts} - ALERTA CRÍTICA: {evento}")
            print(f"      PIEZAS EN LÍNEA: {piezas}")
            print(f"      DIAGNÓSTICO IA: {diagnostico}")
            print("="*60 + "\n")
            
        else:
            # Telemetría normal
            status = data.get('status', 'OK')
            piezas = data.get('piezas', 0)
            # Limpiamos la línea con espacios al final para evitar rastro de texto previo
            print(f"[*] {ts} - Status: {status} | Unidades: {piezas} | Sistema Nominal      ", end='\r')
            
    except Exception as e:
        print(f"\n[ERROR] Error al procesar mensaje: {e}")

# Configurar el cliente con la versión de API compatible
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1, "Monitor_Dashboard")
client.on_message = on_message

print("--- DASHBOARD AEGIS INICIADO (Esperando latidos del sistema...) ---")

# Lógica de reintento para el monitor local
conectado = False
while not conectado:
    try:
        client.connect(BROKER, 1883, 60)
        conectado = True
    except Exception as e:
        print(f"Buscando Broker en {BROKER}:1883... (Asegurate que Docker esté arriba)", end='\r')
        time.sleep(2)

# Suscripción a los canales
for topic, qos in TOPICS:
    client.subscribe(topic, qos=qos)

try:
    client.loop_forever()
except KeyboardInterrupt:
    print("\nMonitor detenido por el usuario.")
except Exception as e:
    print(f"\nFalla de conexión: {e}")