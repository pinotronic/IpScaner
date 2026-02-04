import subprocess
import re
import time
from datetime import datetime
from database import DatabaseManager

class NetworkMonitor:
    def __init__(self, db_manager):
        self.db = db_manager
        self.umbral_alerta = 20  # milisegundos
    
    def hacer_ping(self, ip):
        """Realiza ping a una IP y retorna el tiempo de respuesta"""
        try:
            # Para Windows
            if hasattr(subprocess, 'CREATE_NO_WINDOW'):
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            else:
                startupinfo = None
            
            # Ejecutar ping con 4 paquetes
            resultado = subprocess.run(
                ['ping', '-n', '4', ip],
                capture_output=True,
                text=True,
                timeout=10,
                startupinfo=startupinfo
            )
            
            # Buscar el tiempo promedio en la salida
            lineas = resultado.stdout.split('\n')
            for linea in lineas:
                if 'Promedio' in linea or 'Average' in linea:
                    match = re.search(r'= (\d+)ms', linea)
                    if match:
                        tiempo = int(match.group(1))
                        return tiempo, 'exitoso'
            
            # Si no se encuentra promedio, buscar último tiempo
            for linea in reversed(lineas):
                match = re.search(r'= (\d+)ms', linea)
                if match:
                    tiempo = int(match.group(1))
                    return tiempo, 'exitoso'
            
            # Si hay respuesta pero no se pudo extraer tiempo
            if "Destino de red inaccesible" in resultado.stdout or "unreachable" in resultado.stdout:
                return None, 'error'
            
            return None, 'timeout'
            
        except subprocess.TimeoutExpired:
            return None, 'timeout'
        except Exception as e:
            print(f"Error haciendo ping a {ip}: {e}")
            return None, 'error'
    
    def monitorear_dispositivos(self):
        """Monitorea todos los dispositivos activos"""
        dispositivos = self.db.get_dispositivos(activos=True)
        
        for dispositivo in dispositivos:
            ip = dispositivo['ip']
            dispositivo_id = dispositivo['id']
            
            print(f"Haciendo ping a {ip}...")
            tiempo_respuesta, estado = self.hacer_ping(ip)
            
            # Registrar resultado
            self.db.add_resultado_ping(dispositivo_id, tiempo_respuesta, estado)
            
            # Verificar si hay alerta
            if estado == 'exitoso' and tiempo_respuesta is not None:
                if tiempo_respuesta > self.umbral_alerta:
                    mensaje = f"Ping alto: {tiempo_respuesta}ms (umbral: {self.umbral_alerta}ms)"
                    self.db.add_alerta(dispositivo_id, tiempo_respuesta, mensaje)
                    print(f"ALERTA: {mensaje}")
            elif estado == 'timeout':
                mensaje = "Timeout - No hay respuesta del dispositivo"
                self.db.add_alerta(dispositivo_id, None, mensaje)
                print(f"ALERTA: {mensaje}")
            elif estado == 'error':
                mensaje = "Error de red - Dispositivo inaccesible"
                self.db.add_alerta(dispositivo_id, None, mensaje)
                print(f"ALERTA: {mensaje}")
            
            time.sleep(1)  # Pequeña pausa entre pings
    
    def ejecutar_monitoreo_continuo(self, intervalo=60):
        """Ejecuta monitoreo continuo cada intervalo de tiempo (segundos)"""
        print(f"Iniciando monitoreo continuo (intervalo: {intervalo}s)")
        while True:
            try:
                self.monitorear_dispositivos()
                print(f"Esperando {intervalo} segundos para el próximo ciclo...")
                time.sleep(intervalo)
            except KeyboardInterrupt:
                print("Monitoreo detenido por el usuario")
                break
            except Exception as e:
                print(f"Error en monitoreo: {e}")
                time.sleep(intervalo)