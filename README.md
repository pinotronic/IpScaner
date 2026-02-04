# IPSCANER - Sistema de Monitoreo de Red

## 📋 Descripción General

**IPSCANER** es una aplicación de escritorio desarrollada en Python que permite monitorear la disponibilidad y el rendimiento de dispositivos en una red mediante ping. Proporciona una interfaz gráfica intuitiva con capacidades de visualización de datos mediante gráficos, gestión de dispositivos y generación de alertas.

### Características Principales

- ✅ **Monitoreo de Dispositivos**: Realiza ping a múltiples direcciones IP de forma manual o continua
- ✅ **Gestión de Dispositivos**: Agregar, editar y eliminar dispositivos a monitorear
- ✅ **Gráficos Comparativos**: Visualiza los tiempos de respuesta de todos los dispositivos en tiempo real
- ✅ **Historial Detallado**: Mantiene un registro completo de todos los pings realizados
- ✅ **Sistema de Alertas**: Genera alertas cuando los tiempos de respuesta superan el umbral (20ms)
- ✅ **Base de Datos**: Almacena todos los datos en SQLite para análisis histórico

---

## 🚀 Requisitos Previos

### Sistema Operativo
- Windows 10/11 o superior
- Acceso a conexión de red

### Software Requerido
- Python 3.12 o superior

### Librerías Python
```
matplotlib==3.10.8
numpy==2.4.2
```

---

## 📦 Instalación y Configuración

### 1. Descargar el Proyecto
```bash
cd C:\Users\pvargas\Desktop\IPSCANER
```

### 2. Crear Entorno Virtual (Recomendado)
```powershell
python -m venv env
.\env\Scripts\Activate.ps1
```

### 3. Instalar Dependencias
```bash
pip install matplotlib
```

### 4. Ejecutar la Aplicación
```bash
python main.py
```

La aplicación se abrirá con una ventana gráfica lista para usar.

---

## 📁 Estructura del Proyecto

```
IPSCANER/
├── main.py                 # Punto de entrada de la aplicación
├── gui.py                  # Interfaz gráfica (Tkinter)
├── database.py             # Gestor de base de datos (SQLite)
├── monitor.py              # Lógica de monitoreo y ping
├── setup_database.sql      # Script de inicialización de BD
├── monitoreo_red.db        # Base de datos SQLite
├── env/                    # Entorno virtual Python
├── __pycache__/            # Caché de Python
└── README.md              # Este archivo
```

---

## 🎯 Guía de Uso

### Interfaz Principal

La aplicación se divide en **4 pestañas principales**:

#### 1️⃣ **Pestaña "Resumen"**
- Muestra el estado actual de todos los dispositivos
- Columnas: IP, Descripción, Último Ping, Estado, Alertas
- Código de colores:
  - 🟢 Verde: Estado normal
  - 🟠 Naranja: Alertas pendientes
  - 🔴 Rojo: Error o timeout

#### 2️⃣ **Pestaña "Dispositivos"**
- **Gestión de dispositivos**: Agregar, editar y eliminar
- Formulario con campos:
  - **IP**: Dirección IP del dispositivo
  - **Descripción**: Nombre o descripción del dispositivo
  - **Activo**: Checkbox para activar/desactivar monitoreo
- Botones:
  - Agregar
  - Actualizar
  - Eliminar
  - Limpiar

#### 3️⃣ **Pestaña "Gráficos"**
- **Gráfico Individual**: Selecciona un dispositivo y visualiza su historial de pings
- **Gráfico Comparativo**: Compara los tiempos de respuesta de todas las IPs
- Controles:
  - Selector de dispositivo (gráfico individual)
  - Cantidad de registros a mostrar (10, 20, 50, 100)
  - Botones para generar gráficos

#### 4️⃣ **Pestaña "Historial"**
- Historial completo de todos los pings realizados
- Columnas: Fecha, IP, Descripción, Tiempo (ms), Estado

### Barra de Control

- **Ejecutar Ping Ahora**: Realiza un ping inmediato a todos los dispositivos y muestra el gráfico comparativo
- **Iniciar Monitoreo Continuo**: Ejecuta pings cada 60 segundos automáticamente
- **Detener Monitoreo**: Detiene el monitoreo continuo
- **Actualizar**: Actualiza todos los datos mostrados
- **Salir**: Cierra la aplicación

### Workflow Típico

1. Acceder a la pestaña "Dispositivos"
2. Agregar las IPs que deseas monitorear
3. Hacer clic en "Ejecutar Ping Ahora"
4. Ver automáticamente el gráfico comparativo en la pestaña "Gráficos"
5. (Opcional) Iniciar "Monitoreo Continuo" para vigilancia automática

---

## 🏗️ Diagramas UML

### Diagrama de Clases

```mermaid
classDiagram
    class DatabaseManager {
        -db_name: str
        -init_database()
        -execute_query(query, params)
        +get_dispositivos(activos)
        +add_dispositivo(ip, descripcion)
        +update_dispositivo(id, ip, desc, activo)
        +delete_dispositivo(id)
        +add_resultado_ping(dev_id, tiempo, estado)
        +add_alerta(dev_id, tiempo, mensaje)
        +get_resultados_recientes(limite)
        +get_alertas_no_leidas()
        +get_historial_ping(dev_id, limite)
        +get_resumen_actual()
    }

    class NetworkMonitor {
        -db: DatabaseManager
        -umbral_alerta: int
        +hacer_ping(ip)
        +monitorear_dispositivos()
        +ejecutar_monitoreo_continuo(intervalo)
    }

    class NetworkMonitorGUI {
        -root: Tk
        -db: DatabaseManager
        -monitor: NetworkMonitor
        -monitoring_active: bool
        -setup_ui()
        -setup_tab_resumen()
        -setup_tab_dispositivos()
        -setup_tab_graficos()
        -setup_tab_historial()
        +actualizar_resumen()
        +cargar_dispositivos()
        +cargar_historial()
        +generar_grafico()
        +generar_grafico_comparativo()
        +ejecutar_ping_manual()
        +iniciar_monitoreo()
        +detener_monitoreo()
    }

    NetworkMonitorGUI --> DatabaseManager
    NetworkMonitorGUI --> NetworkMonitor
    NetworkMonitor --> DatabaseManager
```

### Diagrama de Casos de Uso

```mermaid
graph TB
    Actor[Usuario]
    
    Actor -->|1| AgregarDev["Agregar Dispositivo"]
    Actor -->|2| EditarDev["Editar Dispositivo"]
    Actor -->|3| EliminarDev["Eliminar Dispositivo"]
    Actor -->|4| EjecutarPing["Ejecutar Ping Manual"]
    Actor -->|5| IniciarMonitoreo["Iniciar Monitoreo Continuo"]
    Actor -->|6| VerGraficos["Ver Gráficos"]
    Actor -->|7| ConsultarHistorial["Consultar Historial"]
    
    EjecutarPing -->|genera| Alertas["Alertas de Rendimiento"]
    IniciarMonitoreo -->|genera| Alertas
    EjecutarPing -->|muestra| Graficos["Gráficos Comparativos"]
    
    AgregarDev -->|almacena en| BD["Base de Datos SQLite"]
    EditarDev -->|actualiza| BD
    EliminarDev -->|elimina de| BD
    EjecutarPing -->|registra en| BD
    ConsultarHistorial -->|consulta| BD
```

### Diagrama de Flujo - Ejecución de Ping

```mermaid
graph TD
    A["Inicio: Ejecutar Ping"] --> B["Obtener dispositivos activos"]
    B --> C{"¿Hay dispositivos?"}
    C -->|No| D["Mostrar mensaje"]
    C -->|Sí| E["Para cada dispositivo"]
    E --> F["Ejecutar comando PING"]
    F --> G{"¿Respuesta exitosa?"}
    G -->|Sí| H["Extraer tiempo de respuesta"]
    G -->|No| I["Registrar como timeout/error"]
    H --> J{"¿Tiempo > umbral 20ms?"}
    J -->|Sí| K["Generar alerta"]
    J -->|No| L["Registrar resultado normal"]
    K --> M["Guardar en BD"]
    I --> M
    L --> M
    M --> N{"¿Más dispositivos?"}
    N -->|Sí| E
    N -->|No| O["Mostrar gráfico comparativo"]
    O --> P["Fin"]
```

### Diagrama de Secuencia - Monitoreo Continuo

```mermaid
sequenceDiagram
    participant U as Usuario
    participant GUI as GUI
    participant Monitor as NetworkMonitor
    participant DB as DatabaseManager
    participant Network as Red/PING

    U->>GUI: Clic en "Iniciar Monitoreo"
    GUI->>Monitor: Inicia monitoreo continuo
    
    loop Cada 60 segundos
        Monitor->>DB: get_dispositivos(activos=True)
        DB-->>Monitor: Lista de dispositivos
        
        loop Para cada dispositivo
            Monitor->>Network: ping -n 4 [IP]
            Network-->>Monitor: Tiempo de respuesta
            Monitor->>DB: add_resultado_ping()
            
            alt Tiempo > 20ms
                Monitor->>DB: add_alerta()
            end
        end
        
        Monitor->>GUI: Actualizar datos
        GUI->>GUI: Refrescar tablas y gráficos
    end
    
    U->>GUI: Clic en "Detener Monitoreo"
    GUI->>Monitor: Detiene monitoreo
    Monitor-->>GUI: Monitoreo detenido
```

### Diagrama de Entidad-Relación - Base de Datos

```mermaid
erDiagram
    DISPOSITIVOS ||--o{ RESULTADOS_PING : tiene
    DISPOSITIVOS ||--o{ ALERTAS : genera
    
    DISPOSITIVOS {
        int id PK
        string ip UK
        string descripcion
        boolean activo
        timestamp fecha_creacion
    }
    
    RESULTADOS_PING {
        int id PK
        int dispositivo_id FK
        timestamp fecha_hora
        float tiempo_respuesta
        string estado
    }
    
    ALERTAS {
        int id PK
        int dispositivo_id FK
        timestamp fecha_hora
        float tiempo_respuesta
        string mensaje
        boolean leida
    }
```

---

## 🔧 Arquitectura Técnica

### Capas de la Aplicación

```
┌─────────────────────────────────────────┐
│   Capa de Presentación (GUI.py)         │
│   - Tkinter (Interfaz gráfica)          │
│   - Matplotlib (Gráficos)               │
└──────────────┬──────────────────────────┘
               │
┌──────────────▼──────────────────────────┐
│   Capa de Lógica (Monitor.py)           │
│   - Lógica de ping                      │
│   - Procesamiento de resultados         │
└──────────────┬──────────────────────────┘
               │
┌──────────────▼──────────────────────────┐
│   Capa de Datos (Database.py)           │
│   - Gestión de SQLite                   │
│   - Persistencia de datos               │
└──────────────┬──────────────────────────┘
               │
┌──────────────▼──────────────────────────┐
│   Base de Datos (monitoreo_red.db)      │
│   - SQLite                              │
└─────────────────────────────────────────┘
```

---

## 📊 Características Detalladas

### Sistema de Alertas
- **Umbral**: 20 milisegundos
- **Tipos de alerta**:
  - Ping alto (tiempo > 20ms)
  - Timeout (sin respuesta)
  - Error de red (dispositivo inaccesible)

### Gráficos
- **Gráfico Individual**: Línea temporal del dispositivo seleccionado
- **Gráfico Comparativo**: Barras comparativas de todas las IPs
  - Verde: Rendimiento normal (≤20ms)
  - Rojo: Rendimiento bajo (>20ms)

### Base de Datos
- Almacenamiento automático de resultados
- Historial completo de pings
- Registro de alertas con marca de tiempo
- Permite análisis histórico y tendencias

---

## 🐛 Solución de Problemas

### La aplicación no inicia
```bash
# Verifica que Python 3.12 esté instalado
python --version

# Instala las dependencias
pip install matplotlib
```

### No se ve la ventana gráfica
- Asegúrate de ejecutar desde el directorio correcto
- Verifica que no hay otra instancia de la aplicación ejecutándose

### Error "ModuleNotFoundError: No module named 'matplotlib'"
```bash
pip install matplotlib
```

### La base de datos está corrupta
- Elimina `monitoreo_red.db` y vuelve a ejecutar la aplicación
- Se recreará automáticamente con la estructura inicial

---

## 📝 Notas Técnicas

### Comando PING en Windows
- Utiliza `ping -n 4` para enviar 4 paquetes
- Timeout por defecto: 10 segundos
- Extrae el tiempo promedio de la respuesta

### Intervalo de Monitoreo Continuo
- Por defecto: 60 segundos entre ciclos
- Cada ciclo realiza ping a todos los dispositivos activos
- Los resultados se registran automáticamente

### Rendimiento
- Aplicación optimizada para hasta 50-100 dispositivos
- Gráficos generados con matplotlib
- Base de datos SQLite local (sin servidor requerido)

---

## 👨‍💻 Desarrollo

### Estructura del Código
- **main.py**: Punto de entrada (20 líneas)
- **gui.py**: Interfaz gráfica (575 líneas)
- **database.py**: Gestión de datos (175 líneas)
- **monitor.py**: Lógica de monitoreo (103 líneas)

### Tecnologías Utilizadas
- **Framework GUI**: Tkinter (estándar de Python)
- **Visualización**: Matplotlib
- **Base de Datos**: SQLite3
- **Lenguaje**: Python 3.12
- **Sistema Operativo**: Windows

---

## 📄 Licencia

Este proyecto es de código abierto y está disponible para uso personal y educativo.

---

## 📧 Contacto y Soporte

Para reportar problemas o sugerencias de mejora, contacta al desarrollador.

---

**Última actualización**: Febrero 2026
**Versión**: 1.0.0
