from A_estrella import AEstrella
from VisorMapas import VisorMapas

from PyQt6.QtWidgets import QApplication
import sys


from PyQt6.QtWidgets import QApplication
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtCore import QUrl, Qt
import sys
import os

"""app = QApplication(sys.argv)

view = QWebEngineView()

ruta = os.path.abspath("mapa_paso_0.html")
print("Cargando:", ruta)

view.load(QUrl.fromLocalFile(ruta))
view.show()

sys.exit(app.exec())
"""


# Crear objeto
aestrella = AEstrella()

# Ejecutar algoritmo
camino, costo, historial = aestrella.ejecutar_astar()

print("Costo total:", costo)

# Generar mapas
mapas = aestrella.generar_mapas(historial, camino)


import os

for m in mapas:
    print(m, "EXISTE:", os.path.exists(m))
    print(os.path.abspath(m))

app = QApplication(sys.argv)
ventana = VisorMapas(mapas)
ventana.show()
sys.exit(app.exec())