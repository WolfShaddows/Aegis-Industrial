# Aegis Industrial v1.0

> **Real-time Industrial Quality Control System powered by Edge AI & LLM**

Aegis es un sistema de inspección automatizada que combina Computer Vision, IoT e Inteligencia Artificial Generativa para detectar fallas en líneas de producción y generar diagnósticos técnicos instantáneos.

---

## Tecnologías Core

* **Deep Learning:** YOLOv8 (Ultralytics) para detección de objetos.
* **GenAI:** DeepSeek-Coder-V2 (vía Ollama) para razonamiento de fallas.
* **Mensajería:** MQTT (Mosquitto) con soporte para WebSockets.
* **Backend:** Python 3.9 + SQLite3.
* **Frontend:** React + Vite + Lucide Icons.
* **Orquestación:** Docker & Docker Compose.

---

## Arquitectura del Sistema

El ecosistema opera bajo una arquitectura de microservicios desacoplados:

1. **AI Core (Backend):**
   Procesa el flujo de video, ejecuta la inferencia de visión y consulta al LLM ante anomalías.

2. **Broker (Mosquitto):**
   Centraliza el flujo de telemetría y gestiona las alertas críticas.

3. **Dashboard (Frontend):**
   Interfaz reactiva para la observabilidad y log de eventos en tiempo real.

4. **Database (Persistence):**
   Registro inmutable de eventos en SQLite3 para auditoría técnica y análisis histórico.

---

## Requisitos Previos

* Docker & Docker Compose instalado en el sistema.
* Ollama instalado y ejecutándose en el host.
* Modelo de lenguaje descargado:

  ```bash
  ollama pull deepseek-coder-v2:16b-lite-instruct-q4_0
  ```
* Node.js y npm (para el despliegue del frontend).

---

## Instalación y Ejecución

### 1. Preparación de Ollama (Host)

Para permitir que el contenedor Docker se comunique con Ollama en Windows/Linux, se debe configurar la variable de entorno de host:

```powershell
# En PowerShell (Windows)
$env:OLLAMA_HOST="0.0.0.0"
ollama serve
```

---

### 2. Despliegue de Contenedores

Desde la raíz del proyecto, levantar los servicios de Backend y Broker:

```bash
docker-compose up -d
```

---

### 3. Lanzamiento del Dashboard

Instalar dependencias y ejecutar el servidor de desarrollo para la interfaz:

```bash
cd frontend
npm install
npm run dev
```

---

## Estructura de Archivos Críticos

* `backend/models/yolov8n.pt` → Pesos del modelo de detección.
* `backend/bolt-detection.mp4` → Dataset de video para simulación de línea.
* `data/aegis_industrial.db` → Base de datos relacional de eventos.

---

## Resultados y Validación

* Inferencia de visión con latencia inferior a 100ms.
* Diagnóstico técnico asíncrono basado en lenguaje natural.
* Capacidad de procesamiento en el borde (Edge Computing) sin dependencia de servicios cloud externos.
* Sistema agnóstico a la fuente: preparado para integración directa con cámaras IP e industriales.

---

## Autor

**Wolfshadows dev**
Especialista en Desarrollo de Producto & IA.
