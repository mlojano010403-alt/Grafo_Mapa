from A_estrella_1 import AEstrella
from VisorMapas_1 import VisorMapas
from PyQt6.QtWidgets import QApplication
import sys
import os

# 1. Inicializar la aplicación de IA
# El algoritmo A* encontrará la ruta de menor coste [cite: 867, 869]
aestrella = AEstrella()

# ... (resto de tus imports)


# 1. Ejecutar algoritmo
camino, costo, historial = aestrella.ejecutar_astar()

# 2. Generar datos (ahora 'mapas' es una lista de diccionarios)
mapas_con_datos = aestrella.generar_mapas(historial, camino)

# Correcto: Accedemos a la ruta dentro del diccionario
for m in mapas_con_datos:
    ruta_archivo = m['ruta']
    if not os.path.exists(ruta_archivo):
        print(f"⚠️ Error: No se encontró el archivo {ruta_archivo}")

# 3. Iniciar Visor (PyQt6 leerá los diccionarios)
app = QApplication(sys.argv)
ventana = VisorMapas(mapas_con_datos) # Pasamos la lista de dicts
ventana.show()
sys.exit(app.exec())