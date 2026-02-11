import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from datetime import datetime, timedelta
import threading
import time
from database import DatabaseManager
from monitor import NetworkMonitor

class NetworkMonitorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Monitoreo de Red")
        self.root.geometry("1200x700")
        
        # Configurar base de datos y monitor
        self.db = DatabaseManager()
        self.monitor = NetworkMonitor(self.db)
        
        # Variable para controlar el monitoreo en segundo plano
        self.monitoring_thread = None
        self.monitoring_active = False
        
        self.setup_ui()
        self.actualizar_resumen()
        
    def setup_ui(self):
        # Crear pestañas
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Pestaña 1: Resumen y alertas
        self.tab_resumen = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_resumen, text='Resumen')
        self.setup_tab_resumen()
        
        # Pestaña 2: Gestión de dispositivos
        self.tab_dispositivos = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_dispositivos, text='Dispositivos')
        self.setup_tab_dispositivos()
        
        # Pestaña 3: Gráficos
        self.tab_graficos = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_graficos, text='Gráficos')
        self.setup_tab_graficos()
        
        # Pestaña 4: Historial
        self.tab_historial = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_historial, text='Historial')
        self.setup_tab_historial()
        
        # Pestaña 5: Acerca de
        self.tab_acerca_de = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_acerca_de, text='Acerca de')
        self.setup_tab_acerca_de()
        
        # Barra de estado
        self.status_bar = tk.Label(self.root, text="Listo", bd=1, relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Botones de control
        control_frame = tk.Frame(self.root)
        control_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Button(control_frame, text="Ejecutar Ping Ahora", 
                 command=self.ejecutar_ping_manual, bg="lightblue").pack(side=tk.LEFT, padx=5)
        
        tk.Button(control_frame, text="Iniciar Monitoreo Continuo", 
                 command=self.iniciar_monitoreo, bg="lightgreen").pack(side=tk.LEFT, padx=5)
        
        tk.Button(control_frame, text="Detener Monitoreo", 
                 command=self.detener_monitoreo, bg="lightcoral").pack(side=tk.LEFT, padx=5)
        
        tk.Button(control_frame, text="Actualizar", 
                 command=self.actualizar_todo).pack(side=tk.LEFT, padx=5)
        
        tk.Button(control_frame, text="Salir", 
                 command=self.root.quit, bg="red", fg="white").pack(side=tk.RIGHT, padx=5)
    
    def setup_tab_resumen(self):
        # Frame para resumen de dispositivos
        frame_resumen = ttk.LabelFrame(self.tab_resumen, text="Estado Actual de Dispositivos")
        frame_resumen.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Treeview para mostrar resumen
        columns = ('IP', 'Descripción', 'Último Ping', 'Estado', 'Alertas')
        self.tree_resumen = ttk.Treeview(frame_resumen, columns=columns, show='headings')
        
        for col in columns:
            self.tree_resumen.heading(col, text=col)
            self.tree_resumen.column(col, width=150)
        
        self.tree_resumen.column('Descripción', width=200)
        
        scrollbar = ttk.Scrollbar(frame_resumen, orient=tk.VERTICAL, command=self.tree_resumen.yview)
        self.tree_resumen.configure(yscrollcommand=scrollbar.set)
        
        self.tree_resumen.pack(side=tk.LEFT, fill='both', expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Frame para alertas
        frame_alertas = ttk.LabelFrame(self.tab_resumen, text="Alertas Recientes")
        frame_alertas.pack(fill='both', expand=True, padx=10, pady=10)
        
        columns_alertas = ('Fecha', 'IP', 'Mensaje', 'Tiempo')
        self.tree_alertas = ttk.Treeview(frame_alertas, columns=columns_alertas, show='headings')
        
        for col in columns_alertas:
            self.tree_alertas.heading(col, text=col)
            self.tree_alertas.column(col, width=150)
        
        self.tree_alertas.column('Mensaje', width=300)
        
        scrollbar_alertas = ttk.Scrollbar(frame_alertas, orient=tk.VERTICAL, command=self.tree_alertas.yview)
        self.tree_alertas.configure(yscrollcommand=scrollbar_alertas.set)
        
        self.tree_alertas.pack(side=tk.LEFT, fill='both', expand=True)
        scrollbar_alertas.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Botón para marcar alertas como leídas
        tk.Button(frame_alertas, text="Marcar como Leída", 
                 command=self.marcar_alerta_leida).pack(pady=5)
    
    def setup_tab_dispositivos(self):
        # Frame para lista de dispositivos
        frame_lista = ttk.LabelFrame(self.tab_dispositivos, text="Dispositivos Configurados")
        frame_lista.pack(fill='both', expand=True, padx=10, pady=10)
        
        columns = ('ID', 'IP', 'Descripción', 'Activo')
        self.tree_dispositivos = ttk.Treeview(frame_lista, columns=columns, show='headings')
        
        for col in columns:
            self.tree_dispositivos.heading(col, text=col)
            self.tree_dispositivos.column(col, width=100)
        
        self.tree_dispositivos.column('Descripción', width=200)
        
        scrollbar = ttk.Scrollbar(frame_lista, orient=tk.VERTICAL, command=self.tree_dispositivos.yview)
        self.tree_dispositivos.configure(yscrollcommand=scrollbar.set)
        
        self.tree_dispositivos.pack(side=tk.LEFT, fill='both', expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Frame para formulario
        frame_form = ttk.LabelFrame(self.tab_dispositivos, text="Agregar/Editar Dispositivo")
        frame_form.pack(fill='x', padx=10, pady=10)
        
        # Campos del formulario
        tk.Label(frame_form, text="IP:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        self.entry_ip = tk.Entry(frame_form, width=20)
        self.entry_ip.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(frame_form, text="Descripción:").grid(row=0, column=2, padx=5, pady=5, sticky=tk.W)
        self.entry_desc = tk.Entry(frame_form, width=30)
        self.entry_desc.grid(row=0, column=3, padx=5, pady=5)
        
        self.chk_activo_var = tk.BooleanVar(value=True)
        self.chk_activo = tk.Checkbutton(frame_form, text="Activo", variable=self.chk_activo_var)
        self.chk_activo.grid(row=0, column=4, padx=5, pady=5)
        
        # Botones
        btn_frame = tk.Frame(frame_form)
        btn_frame.grid(row=1, column=0, columnspan=5, pady=10)
        
        tk.Button(btn_frame, text="Agregar", command=self.agregar_dispositivo, bg="lightgreen").pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Actualizar", command=self.actualizar_dispositivo, bg="lightblue").pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Eliminar", command=self.eliminar_dispositivo, bg="lightcoral").pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Limpiar", command=self.limpiar_formulario).pack(side=tk.LEFT, padx=5)
        
        # Enlazar selección en treeview
        self.tree_dispositivos.bind('<<TreeviewSelect>>', self.seleccionar_dispositivo)
        
        # Cargar dispositivos
        self.cargar_dispositivos()
    
    def setup_tab_graficos(self):
        # Frame para controles de gráficos
        frame_controles = tk.Frame(self.tab_graficos)
        frame_controles.pack(fill='x', padx=10, pady=5)
        
        tk.Label(frame_controles, text="Dispositivo:").pack(side=tk.LEFT, padx=5)
        
        # Combobox para seleccionar dispositivo
        self.combo_dispositivos_grafico = ttk.Combobox(frame_controles, state='readonly', width=30)
        self.combo_dispositivos_grafico.pack(side=tk.LEFT, padx=5)
        
        tk.Label(frame_controles, text="Registros:").pack(side=tk.LEFT, padx=5)
        
        # Combobox para cantidad de registros
        self.combo_registros = ttk.Combobox(frame_controles, values=[10, 20, 50, 100], state='readonly', width=10)
        self.combo_registros.set(50)
        self.combo_registros.pack(side=tk.LEFT, padx=5)
        
        tk.Button(frame_controles, text="Generar Gráfico", 
                 command=self.generar_grafico, bg="lightblue").pack(side=tk.LEFT, padx=10)
        
        tk.Button(frame_controles, text="Gráfico Comparativo (Todas las IPs)", 
                 command=self.generar_grafico_comparativo, bg="lightyellow").pack(side=tk.LEFT, padx=10)
        
        # Frame para el gráfico
        self.frame_grafico = tk.Frame(self.tab_graficos)
        self.frame_grafico.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Cargar dispositivos en combobox
        self.actualizar_combo_dispositivos()
    
    def setup_tab_historial(self):
        # Frame para historial
        frame_historial = ttk.LabelFrame(self.tab_historial, text="Historial de Pings")
        frame_historial.pack(fill='both', expand=True, padx=10, pady=10)
        
        columns = ('Fecha', 'IP', 'Descripción', 'Tiempo (ms)', 'Estado')
        self.tree_historial = ttk.Treeview(frame_historial, columns=columns, show='headings')
        
        for col in columns:
            self.tree_historial.heading(col, text=col)
            self.tree_historial.column(col, width=120)
        
        self.tree_historial.column('Descripción', width=150)
        self.tree_historial.column('Fecha', width=150)
        
        scrollbar = ttk.Scrollbar(frame_historial, orient=tk.VERTICAL, command=self.tree_historial.yview)
        self.tree_historial.configure(yscrollcommand=scrollbar.set)
        
        self.tree_historial.pack(side=tk.LEFT, fill='both', expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Cargar historial
        self.cargar_historial()
    
    def setup_tab_acerca_de(self):
        """Configura la pestaña de información sobre la aplicación"""
        # Frame principal centrado
        main_frame = tk.Frame(self.tab_acerca_de)
        main_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        
        # Título
        titulo = tk.Label(
            main_frame,
            text="IPSCANER",
            font=("Arial", 28, "bold"),
            fg="#1f77b4"
        )
        titulo.pack(pady=20)
        
        # Subtítulo
        subtitulo = tk.Label(
            main_frame,
            text="Sistema de Monitoreo de Red",
            font=("Arial", 14),
            fg="#555555"
        )
        subtitulo.pack(pady=5)
        
        # Separador
        separator1 = ttk.Separator(main_frame, orient='horizontal')
        separator1.pack(fill='x', pady=15, padx=20)
        
        # Información de licencia
        info_frame = tk.Frame(main_frame, bg="#f0f0f0", relief=tk.SUNKEN, bd=1)
        info_frame.pack(pady=20, padx=20, fill='both')
        
        # Licenciado a
        lic_label = tk.Label(
            info_frame,
            text="LICENCIADO A:",
            font=("Arial", 11, "bold"),
            bg="#f0f0f0",
            fg="#000000"
        )
        lic_label.pack(pady=(15, 5), padx=15, anchor='w')
        
        lic_value = tk.Label(
            info_frame,
            text="Departamento de Redes / Monitoreo",
            font=("Arial", 11),
            bg="#f0f0f0",
            fg="#1f77b4"
        )
        lic_value.pack(padx=30, anchor='w')
        
        # Separador interno
        separator2 = ttk.Separator(info_frame, orient='horizontal')
        separator2.pack(fill='x', pady=10, padx=15)
        
        # Desarrollado por
        dev_label = tk.Label(
            info_frame,
            text="DESARROLLADO POR:",
            font=("Arial", 11, "bold"),
            bg="#f0f0f0",
            fg="#000000"
        )
        dev_label.pack(pady=(10, 5), padx=15, anchor='w')
        
        dev_value = tk.Label(
            info_frame,
            text="Departamento GeoProcesos",
            font=("Arial", 11),
            bg="#f0f0f0",
            fg="#1f77b4"
        )
        dev_value.pack(padx=30, anchor='w')
        
        # Responsable
        resp_label = tk.Label(
            info_frame,
            text="RESPONSABLE:",
            font=("Arial", 11, "bold"),
            bg="#f0f0f0",
            fg="#000000"
        )
        resp_label.pack(pady=(10, 5), padx=15, anchor='w')
        
        resp_value = tk.Label(
            info_frame,
            text="PMVM",
            font=("Arial", 11),
            bg="#f0f0f0",
            fg="#1f77b4"
        )
        resp_value.pack(padx=30, anchor='w', pady=(0, 15))
        
        # Separador
        separator3 = ttk.Separator(main_frame, orient='horizontal')
        separator3.pack(fill='x', pady=15, padx=20)
        
        # Información adicional
        info_adicional_frame = tk.Frame(main_frame)
        info_adicional_frame.pack(pady=20)
        
        fecha_label = tk.Label(
            info_adicional_frame,
            text="Fecha de Creación:",
            font=("Arial", 10, "bold"),
            fg="#555555"
        )
        fecha_label.pack(anchor='w')
        
        fecha_value = tk.Label(
            info_adicional_frame,
            text="3 de Febrero de 2026",
            font=("Arial", 10),
            fg="#1f77b4"
        )
        fecha_value.pack(anchor='w')
        
        version_label = tk.Label(
            info_adicional_frame,
            text="Versión:",
            font=("Arial", 10, "bold"),
            fg="#555555"
        )
        version_label.pack(anchor='w', pady=(10, 0))
        
        version_value = tk.Label(
            info_adicional_frame,
            text="1.0.0",
            font=("Arial", 10),
            fg="#1f77b4"
        )
        version_value.pack(anchor='w')
        
        # Descripción
        desc_frame = tk.Frame(main_frame)
        desc_frame.pack(pady=20, padx=20, fill='both')
        
        desc_text = tk.Text(
            desc_frame,
            height=6,
            width=60,
            font=("Arial", 10),
            wrap=tk.WORD,
            bg="#ffffff",
            relief=tk.SUNKEN,
            bd=1
        )
        desc_text.pack(fill='both', expand=True)
        
        descripcion = """IPSCANER es una herramienta de monitoreo de red que permite:

• Realizar ping a múltiples direcciones IP
• Generar alertas cuando el rendimiento es bajo
• Visualizar datos mediante gráficos comparativos
• Mantener un historial completo de monitoreo
• Ejecutar monitoreo continuo automático

Desarrollada con Python, Tkinter y SQLite para proporcionar una solución completa y confiable de monitoreo de red."""
        
        desc_text.insert(1.0, descripcion)
        desc_text.config(state=tk.DISABLED)  # Solo lectura
    
    def actualizar_todo(self):
        self.actualizar_resumen()
        self.cargar_dispositivos()
        self.cargar_historial()
        self.cargar_alertas()
        self.actualizar_combo_dispositivos()
        self.status_bar.config(text="Actualizado: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    
    def actualizar_resumen(self):
        # Limpiar treeview
        for item in self.tree_resumen.get_children():
            self.tree_resumen.delete(item)
        
        # Obtener y mostrar resumen
        resumen = self.db.get_resumen_actual()
        
        for dispositivo in resumen:
            ip = dispositivo['ip']
            descripcion = dispositivo['descripcion']
            ultimo_ping = dispositivo['ultimo_ping'] or "N/A"
            ultimo_estado = dispositivo['ultimo_estado'] or "Desconocido"
            alertas = dispositivo['alertas_pendientes'] or 0
            
            # Color según estado
            tag = 'normal'
            if ultimo_estado == 'timeout' or ultimo_estado == 'error':
                tag = 'error'
            elif alertas > 0:
                tag = 'alerta'
            
            self.tree_resumen.insert('', 'end', 
                                   values=(ip, descripcion, ultimo_ping, ultimo_estado, alertas),
                                   tags=(tag,))
        
        # Configurar colores
        self.tree_resumen.tag_configure('normal', foreground='black')
        self.tree_resumen.tag_configure('alerta', foreground='orange')
        self.tree_resumen.tag_configure('error', foreground='red')
        
        # Actualizar alertas
        self.cargar_alertas()
    
    def cargar_alertas(self):
        # Limpiar treeview
        for item in self.tree_alertas.get_children():
            self.tree_alertas.delete(item)
        
        # Obtener y mostrar alertas
        alertas = self.db.get_alertas_no_leidas()
        
        for alerta in alertas:
            fecha = alerta['fecha_hora']
            ip = alerta['ip']
            mensaje = alerta['mensaje']
            tiempo = alerta['tiempo_respuesta'] or "N/A"
            
            self.tree_alertas.insert('', 'end', 
                                   values=(fecha, ip, mensaje, tiempo))
    
    def cargar_dispositivos(self):
        # Limpiar treeview
        for item in self.tree_dispositivos.get_children():
            self.tree_dispositivos.delete(item)
        
        # Obtener y mostrar dispositivos
        dispositivos = self.db.get_dispositivos(activos=False)
        
        for dispositivo in dispositivos:
            self.tree_dispositivos.insert('', 'end', 
                                        values=(dispositivo['id'], dispositivo['ip'], 
                                                dispositivo['descripcion'], dispositivo['activo']))
    
    def cargar_historial(self):
        # Limpiar treeview
        for item in self.tree_historial.get_children():
            self.tree_historial.delete(item)
        
        # Obtener y mostrar historial
        historial = self.db.get_resultados_recientes(limite=100)
        
        for registro in historial:
            self.tree_historial.insert('', 'end', 
                                     values=(registro['fecha_hora'], registro['ip'], 
                                             registro['descripcion'], registro['tiempo_respuesta'], 
                                             registro['estado']))
    
    def actualizar_combo_dispositivos(self):
        dispositivos = self.db.get_dispositivos(activos=True)
        valores = [f"{d['ip']} - {d['descripcion']}" for d in dispositivos]
        self.combo_dispositivos_grafico['values'] = valores
        if valores:
            self.combo_dispositivos_grafico.set(valores[0])
    
    def agregar_dispositivo(self):
        ip = self.entry_ip.get().strip()
        descripcion = self.entry_desc.get().strip()
        
        if not ip:
            messagebox.showerror("Error", "La IP es obligatoria")
            return
        
        if self.db.add_dispositivo(ip, descripcion):
            messagebox.showinfo("Éxito", "Dispositivo agregado correctamente")
            self.limpiar_formulario()
            self.cargar_dispositivos()
            self.actualizar_combo_dispositivos()
        else:
            messagebox.showerror("Error", "La IP ya existe en la base de datos")
    
    def seleccionar_dispositivo(self, event):
        seleccion = self.tree_dispositivos.selection()
        if seleccion:
            item = self.tree_dispositivos.item(seleccion[0])
            valores = item['values']
            
            self.entry_ip.delete(0, tk.END)
            self.entry_ip.insert(0, valores[1])
            
            self.entry_desc.delete(0, tk.END)
            self.entry_desc.insert(0, valores[2])
            
            self.chk_activo_var.set(valores[3])
    
    def actualizar_dispositivo(self):
        seleccion = self.tree_dispositivos.selection()
        if not seleccion:
            messagebox.showerror("Error", "Seleccione un dispositivo para actualizar")
            return
        
        item = self.tree_dispositivos.item(seleccion[0])
        dispositivo_id = item['values'][0]
        
        ip = self.entry_ip.get().strip()
        descripcion = self.entry_desc.get().strip()
        activo = self.chk_activo_var.get()
        
        if not ip:
            messagebox.showerror("Error", "La IP es obligatoria")
            return
        
        self.db.update_dispositivo(dispositivo_id, ip, descripcion, activo)
        messagebox.showinfo("Éxito", "Dispositivo actualizado correctamente")
        self.limpiar_formulario()
        self.cargar_dispositivos()
        self.actualizar_combo_dispositivos()
    
    def eliminar_dispositivo(self):
        seleccion = self.tree_dispositivos.selection()
        if not seleccion:
            messagebox.showerror("Error", "Seleccione un dispositivo para eliminar")
            return
        
        if messagebox.askyesno("Confirmar", "¿Está seguro de eliminar este dispositivo?"):
            item = self.tree_dispositivos.item(seleccion[0])
            dispositivo_id = item['values'][0]
            
            self.db.delete_dispositivo(dispositivo_id)
            messagebox.showinfo("Éxito", "Dispositivo eliminado correctamente")
            self.limpiar_formulario()
            self.cargar_dispositivos()
            self.actualizar_combo_dispositivos()
    
    def limpiar_formulario(self):
        self.entry_ip.delete(0, tk.END)
        self.entry_desc.delete(0, tk.END)
        self.chk_activo_var.set(True)
        self.tree_dispositivos.selection_remove(self.tree_dispositivos.selection())
    
    def generar_grafico(self):
        seleccion = self.combo_dispositivos_grafico.get()
        if not seleccion:
            messagebox.showerror("Error", "Seleccione un dispositivo")
            return
        
        # Extraer IP de la selección
        ip = seleccion.split(' - ')[0]
        
        # Obtener dispositivo
        dispositivos = self.db.get_dispositivos(activos=True)
        dispositivo_id = None
        for d in dispositivos:
            if d['ip'] == ip:
                dispositivo_id = d['id']
                break
        
        if not dispositivo_id:
            messagebox.showerror("Error", "Dispositivo no encontrado")
            return
        
        # Obtener historial
        limite = int(self.combo_registros.get())
        historial = self.db.get_historial_ping(dispositivo_id, limite)
        
        if len(historial) < 2:
            messagebox.showwarning("Advertencia", "No hay suficientes datos para generar el gráfico")
            return
        
        # Preparar datos
        fechas = []
        tiempos = []
        
        for registro in reversed(historial):  # Reversar para orden cronológico
            fechas.append(registro['fecha_hora'])
            tiempos.append(registro['tiempo_respuesta'])
        
        # Limpiar frame del gráfico
        for widget in self.frame_grafico.winfo_children():
            widget.destroy()
        
        # Crear figura
        fig = Figure(figsize=(10, 4), dpi=100)
        ax = fig.add_subplot(111)
        
        # Graficar
        ax.plot(fechas, tiempos, marker='o', linestyle='-', color='b')
        ax.axhline(y=20, color='r', linestyle='--', label='Umbral (20ms)')
        
        ax.set_title(f'Tiempos de Ping - {ip}')
        ax.set_xlabel('Fecha/Hora')
        ax.set_ylabel('Tiempo (ms)')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        # Rotar etiquetas de fecha
        fig.autofmt_xdate()
        
        # Mostrar en Tkinter
        canvas = FigureCanvasTkAgg(fig, self.frame_grafico)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True)
    
    def generar_grafico_comparativo(self):
        """Genera un gráfico comparativo mostrando el top 10 de dispositivos con mayor tiempo de respuesta"""
        dispositivos = self.db.get_dispositivos(activos=True)
        
        if not dispositivos:
            messagebox.showwarning("Advertencia", "No hay dispositivos activos")
            return
        
        # Obtener el último ping de cada dispositivo
        datos = []
        total_testeados = 0
        dispositivos_exitosos = 0
        
        for dispositivo in dispositivos:
            historial = self.db.get_historial_ping(dispositivo['id'], limite=1)
            if historial:
                total_testeados += 1
                if historial[0]['tiempo_respuesta'] is not None:
                    dispositivos_exitosos += 1
                    datos.append({
                        'ip': dispositivo['ip'],
                        'descripcion': dispositivo['descripcion'],
                        'tiempo': historial[0]['tiempo_respuesta']
                    })
        
        if not datos:
            messagebox.showwarning("Advertencia", "No hay datos de ping disponibles")
            return
        
        # Ordenar por tiempo de respuesta (mayor a menor) y tomar top 10
        datos_ordenados = sorted(datos, key=lambda x: x['tiempo'], reverse=True)
        top_10 = datos_ordenados[:10]
        
        # Calcular cobertura
        cobertura_porcentaje = (dispositivos_exitosos / total_testeados * 100) if total_testeados > 0 else 0
        
        # Preparar datos para el gráfico
        ips = [d['ip'] for d in top_10]
        tiempos = [d['tiempo'] for d in top_10]
        descripciones = [d['descripcion'] for d in top_10]
        
        # Limpiar frame del gráfico
        for widget in self.frame_grafico.winfo_children():
            widget.destroy()
        
        # Crear figura
        fig = Figure(figsize=(12, 6), dpi=100)
        ax = fig.add_subplot(111)
        
        # Colores: rojo si está sobre el umbral, verde si está bien
        colores = ['red' if t > 20 else 'green' for t in tiempos]
        
        # Graficar barras
        barras = ax.bar(ips, tiempos, color=colores, alpha=0.7, edgecolor='black')
        
        # Agregar línea de umbral
        ax.axhline(y=20, color='orange', linestyle='--', linewidth=2, label='Umbral (20ms)')
        
        # Agregar valores en las barras
        for i, (barra, tiempo) in enumerate(zip(barras, tiempos)):
            ax.text(barra.get_x() + barra.get_width()/2, barra.get_height() + 1, 
                   f'{int(tiempo)}ms', ha='center', va='bottom', fontweight='bold', fontsize=9)
        
        # Título con estadísticas
        titulo = f'Top 10 Dispositivos con Mayor Tiempo de Respuesta\n'
        titulo += f'Total testeados: {total_testeados} | Exitosos: {dispositivos_exitosos} | '
        titulo += f'Cobertura: {cobertura_porcentaje:.1f}%'
        ax.set_title(titulo, fontsize=12, fontweight='bold', pad=20)
        
        ax.set_xlabel('Dirección IP', fontsize=11)
        ax.set_ylabel('Tiempo de Respuesta (ms)', fontsize=11)
        ax.legend(loc='upper right')
        ax.grid(True, alpha=0.3, axis='y')
        
        # Rotar etiquetas de IP para mejor legibilidad
        plt.setp(ax.get_xticklabels(), rotation=45, ha='right')
        
        # Ajustar diseño
        fig.tight_layout()
        
        # Mostrar en Tkinter
        canvas = FigureCanvasTkAgg(fig, self.frame_grafico)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True)
        
        # Agregar interactividad con tooltips
        def on_hover(event):
            if event.inaxes == ax:
                for i, barra in enumerate(barras):
                    if barra.contains(event)[0]:
                        # Mostrar información en la barra de estado
                        info = f"IP: {ips[i]} | Descripción: {descripciones[i]} | Tiempo: {int(tiempos[i])}ms"
                        self.status_bar.config(text=info)
                        return
                # Si no está sobre ninguna barra, restaurar estado
                self.status_bar.config(text="Listo")
        
        # Conectar evento de movimiento del mouse
        canvas.mpl_connect('motion_notify_event', on_hover)
    
    def ejecutar_ping_manual(self):
        self.status_bar.config(text="Ejecutando ping...")
        threading.Thread(target=self._ejecutar_ping_thread, daemon=True).start()
    
    def _ejecutar_ping_thread(self):
        self.monitor.monitorear_dispositivos()
        self.actualizar_todo()
        # Mostrar automáticamente el gráfico comparativo
        self.root.after(0, self.mostrar_grafico_despues_ping)
        self.status_bar.config(text="Ping completado: " + datetime.now().strftime("%H:%M:%S"))
    
    def mostrar_grafico_despues_ping(self):
        """Muestra el gráfico comparativo después de ejecutar los pings y cambia a la pestaña de gráficos"""
        self.notebook.select(self.tab_graficos)  # Cambiar a pestaña de gráficos
        self.generar_grafico_comparativo()
    
    
    def iniciar_monitoreo(self):
        if self.monitoring_active:
            messagebox.showinfo("Información", "El monitoreo ya está en ejecución")
            return
        
        self.monitoring_active = True
        self.monitoring_thread = threading.Thread(target=self._monitoreo_continuo, daemon=True)
        self.monitoring_thread.start()
        self.status_bar.config(text="Monitoreo continuo iniciado")
        messagebox.showinfo("Información", "Monitoreo continuo iniciado")
    
    def _monitoreo_continuo(self):
        while self.monitoring_active:
            self.monitor.monitorear_dispositivos()
            self.root.after(0, self.actualizar_todo)
            
            # Esperar 60 segundos
            for i in range(60):
                if not self.monitoring_active:
                    break
                time.sleep(1)
    
    def detener_monitoreo(self):
        self.monitoring_active = False
        self.status_bar.config(text="Monitoreo detenido")
        messagebox.showinfo("Información", "Monitoreo detenido")
    
    def marcar_alerta_leida(self):
        seleccion = self.tree_alertas.selection()
        if not seleccion:
            messagebox.showerror("Error", "Seleccione una alerta")
            return
        
        item = self.tree_alertas.item(seleccion[0])
        # En una implementación real, necesitaríamos obtener el ID de la alerta
        # Por simplicidad, marcaremos todas como leídas
        self.db.execute_query("UPDATE alertas SET leida = 1 WHERE leida = 0")
        messagebox.showinfo("Éxito", "Alertas marcadas como leídas")
        self.cargar_alertas()