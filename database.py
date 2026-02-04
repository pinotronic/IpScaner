import sqlite3
import os
from datetime import datetime

class DatabaseManager:
    def __init__(self, db_name='monitoreo_red.db'):
        self.db_name = db_name
        self.init_database()
    
    def init_database(self):
        """Inicializa la base de datos y crea las tablas si no existen"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # Crear tabla de dispositivos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS dispositivos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ip TEXT NOT NULL UNIQUE,
                descripcion TEXT,
                activo BOOLEAN DEFAULT 1,
                fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Crear tabla de resultados de ping
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS resultados_ping (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                dispositivo_id INTEGER NOT NULL,
                fecha_hora TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                tiempo_respuesta REAL,
                estado TEXT,
                FOREIGN KEY (dispositivo_id) REFERENCES dispositivos(id)
            )
        ''')
        
        # Crear tabla de alertas
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS alertas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                dispositivo_id INTEGER NOT NULL,
                fecha_hora TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                tiempo_respuesta REAL,
                mensaje TEXT,
                leida BOOLEAN DEFAULT 0,
                FOREIGN KEY (dispositivo_id) REFERENCES dispositivos(id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def execute_query(self, query, params=()):
        """Ejecuta una consulta y retorna los resultados"""
        conn = sqlite3.connect(self.db_name)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(query, params)
        
        if query.strip().upper().startswith('SELECT'):
            result = cursor.fetchall()
        else:
            conn.commit()
            result = cursor.lastrowid
        
        conn.close()
        return result
    
    def get_dispositivos(self, activos=True):
        """Obtiene todos los dispositivos"""
        if activos:
            return self.execute_query("SELECT * FROM dispositivos WHERE activo = 1 ORDER BY ip")
        else:
            return self.execute_query("SELECT * FROM dispositivos ORDER BY ip")
    
    def add_dispositivo(self, ip, descripcion):
        """Agrega un nuevo dispositivo"""
        try:
            self.execute_query(
                "INSERT INTO dispositivos (ip, descripcion) VALUES (?, ?)",
                (ip, descripcion)
            )
            return True
        except sqlite3.IntegrityError:
            return False
    
    def update_dispositivo(self, dispositivo_id, ip, descripcion, activo):
        """Actualiza un dispositivo existente"""
        self.execute_query(
            "UPDATE dispositivos SET ip = ?, descripcion = ?, activo = ? WHERE id = ?",
            (ip, descripcion, activo, dispositivo_id)
        )
        return True
    
    def delete_dispositivo(self, dispositivo_id):
        """Elimina un dispositivo"""
        self.execute_query("DELETE FROM dispositivos WHERE id = ?", (dispositivo_id,))
        return True
    
    def add_resultado_ping(self, dispositivo_id, tiempo_respuesta, estado):
        """Agrega un resultado de ping"""
        self.execute_query(
            "INSERT INTO resultados_ping (dispositivo_id, tiempo_respuesta, estado) VALUES (?, ?, ?)",
            (dispositivo_id, tiempo_respuesta, estado)
        )
        return True
    
    def add_alerta(self, dispositivo_id, tiempo_respuesta, mensaje):
        """Agrega una alerta"""
        self.execute_query(
            "INSERT INTO alertas (dispositivo_id, tiempo_respuesta, mensaje) VALUES (?, ?, ?)",
            (dispositivo_id, tiempo_respuesta, mensaje)
        )
        return True
    
    def get_resultados_recientes(self, limite=50):
        """Obtiene resultados recientes de ping"""
        return self.execute_query('''
            SELECT r.*, d.ip, d.descripcion 
            FROM resultados_ping r 
            JOIN dispositivos d ON r.dispositivo_id = d.id 
            ORDER BY r.fecha_hora DESC 
            LIMIT ?
        ''', (limite,))
    
    def get_alertas_no_leidas(self):
        """Obtiene alertas no leídas"""
        return self.execute_query('''
            SELECT a.*, d.ip, d.descripcion 
            FROM alertas a 
            JOIN dispositivos d ON a.dispositivo_id = d.id 
            WHERE a.leida = 0 
            ORDER BY a.fecha_hora DESC
        ''')
    
    def marcar_alerta_leida(self, alerta_id):
        """Marca una alerta como leída"""
        self.execute_query("UPDATE alertas SET leida = 1 WHERE id = ?", (alerta_id,))
        return True
    
    def get_historial_ping(self, dispositivo_id, limite=100):
        """Obtiene historial de ping para un dispositivo"""
        return self.execute_query('''
            SELECT fecha_hora, tiempo_respuesta 
            FROM resultados_ping 
            WHERE dispositivo_id = ? AND estado = 'exitoso'
            ORDER BY fecha_hora DESC 
            LIMIT ?
        ''', (dispositivo_id, limite))
    
    def get_resumen_actual(self):
        """Obtiene un resumen del estado actual"""
        return self.execute_query('''
            SELECT 
                d.id,
                d.ip,
                d.descripcion,
                (SELECT r.tiempo_respuesta 
                 FROM resultados_ping r 
                 WHERE r.dispositivo_id = d.id 
                 ORDER BY r.fecha_hora DESC 
                 LIMIT 1) as ultimo_ping,
                (SELECT r.estado 
                 FROM resultados_ping r 
                 WHERE r.dispositivo_id = d.id 
                 ORDER BY r.fecha_hora DESC 
                 LIMIT 1) as ultimo_estado,
                (SELECT COUNT(*) 
                 FROM alertas a 
                 WHERE a.dispositivo_id = d.id AND a.leida = 0) as alertas_pendientes
            FROM dispositivos d
            WHERE d.activo = 1
            ORDER BY d.ip
        ''')