import tkinter as tk
from gui import NetworkMonitorGUI
import sqlite3
import os


if __name__ == "__main__":
    
    # Crear ventana principal
    root = tk.Tk()
    app = NetworkMonitorGUI(root)
    
    # Configurar icono (opcional)
    try:
        root.iconbitmap('icon.ico')
    except:
        pass
    
    # Iniciar aplicación
    root.mainloop()