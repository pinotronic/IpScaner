-- Crear tabla de dispositivos a monitorear
CREATE TABLE IF NOT EXISTS dispositivos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ip TEXT NOT NULL UNIQUE,
    descripcion TEXT,
    activo INTEGER DEFAULT 1 CHECK(activo IN (0, 1)),
    fecha_creacion TEXT DEFAULT (datetime('now', 'localtime'))
);

-- Crear tabla de resultados de ping
CREATE TABLE IF NOT EXISTS resultados_ping (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dispositivo_id INTEGER NOT NULL,
    fecha_hora TEXT DEFAULT (datetime('now', 'localtime')),
    tiempo_respuesta REAL,
    estado TEXT CHECK(estado IN ('exitoso', 'timeout', 'error')),
    FOREIGN KEY (dispositivo_id) REFERENCES dispositivos(id) ON DELETE CASCADE
);

-- Crear tabla de alertas
CREATE TABLE IF NOT EXISTS alertas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dispositivo_id INTEGER NOT NULL,
    fecha_hora TEXT DEFAULT (datetime('now', 'localtime')),
    tiempo_respuesta REAL,
    mensaje TEXT,
    leida INTEGER DEFAULT 0 CHECK(leida IN (0, 1)),
    FOREIGN KEY (dispositivo_id) REFERENCES dispositivos(id) ON DELETE CASCADE
);

-- Insertar algunas IPs de ejemplo
INSERT OR IGNORE INTO dispositivos (ip, descripcion) VALUES 
    ('172.16.0.1', 'Router principal'),
    ('172.16.0.2', 'Servidor archivos'),
    ('172.16.0.3', 'Estación trabajo 1'),
    ('172.16.0.4', 'Estación trabajo 2'),
    ('172.16.0.6', 'Impresora red'),
    ('172.16.0.8', 'Switch administrable'),
    ('172.16.0.11', 'Servidor web');