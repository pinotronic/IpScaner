"""
Script para construir el ejecutable de IPSCANER
Ejecutar con: python build_exe.py
"""

import PyInstaller.__main__
import os
import sys

# Crear el ejecutable
args = [
    'main.py',
    '--name=IPSCANER',
    '--onefile',
    '--windowed',
    '--hidden-import=tkinter',
    '--hidden-import=sqlite3',
    '--hidden-import=matplotlib',
    '--hidden-import=numpy',
    '--collect-all=matplotlib',
]

# Agregar icono si existe
if os.path.exists('icon.ico'):
    args.append('--icon=icon.ico')

PyInstaller.__main__.run(args)

print("✓ Ejecutable creado exitosamente en la carpeta 'dist/'")
