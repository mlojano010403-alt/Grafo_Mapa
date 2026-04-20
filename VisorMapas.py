import os
from PyQt6.QtWidgets import QWidget, QPushButton, QVBoxLayout
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtCore import QUrl
from PyQt6.QtWebEngineCore import QWebEngineSettings


class VisorMapas(QWidget):
    def __init__(self, mapas):
        super().__init__()


        if not mapas:
            raise ValueError("No hay mapas")

        self.mapas = mapas
        self.index = 0

        self.view = QWebEngineView()

        self.view.setHtml("<h1>Funciona PyQt</h1>")


        # 🔥 CONFIGURACIÓN CLAVE
        self.view.settings().setAttribute(
            QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, True)
        self.view.settings().setAttribute(
            QWebEngineSettings.WebAttribute.LocalContentCanAccessFileUrls, True)

        # BOTONES
        self.btn_siguiente = QPushButton("Siguiente")
        self.btn_reiniciar = QPushButton("Reiniciar")

        self.btn_siguiente.clicked.connect(self.siguiente)
        self.btn_reiniciar.clicked.connect(self.reiniciar)

        layout = QVBoxLayout()
        layout.addWidget(self.view)
        layout.addWidget(self.btn_siguiente)
        layout.addWidget(self.btn_reiniciar)

        self.setLayout(layout)

        self.cargar_mapa(self.mapas[0])

    def cargar_mapa(self, ruta):
        ruta_abs = os.path.abspath(ruta)
        print("Cargando:", ruta_abs)

        self.view.load(QUrl.fromLocalFile(ruta_abs))

    def siguiente(self):
        if self.index < len(self.mapas) - 1:
            self.index += 1
            self.cargar_mapa(self.mapas[self.index])

    def reiniciar(self):
        self.index = 0
        self.cargar_mapa(self.mapas[0])