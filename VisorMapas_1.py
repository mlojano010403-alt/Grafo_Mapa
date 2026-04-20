import os
from PyQt6.QtWidgets import QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QLabel
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtCore import QUrl, Qt
from PyQt6.QtWebEngineCore import QWebEngineSettings
from PyQt6.QtGui import QFont

class VisorMapas(QWidget):
    def __init__(self, datos_pasos):
        super().__init__()

        if not datos_pasos:
            raise ValueError("No hay datos de ruta")

        self.datos_pasos = datos_pasos
        self.index = 0
        self.setWindowTitle("IA Navigator - Telemetría A*")
        self.resize(1000, 800)

        # 1. SOLUCIÓN AL "ACCESS BLOCKED"
        self.view = QWebEngineView()
        # Definimos un User-Agent de un Chrome real para que Google no nos bloquee
        agente_real = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                       "AppleWebKit/537.36 (KHTML, like Gecko) "
                       "Chrome/119.0.0.0 Safari/537.36")
        self.view.page().profile().setHttpUserAgent(agente_real)

        # Configuraciones de acceso local
        self.view.settings().setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, True)
        self.view.settings().setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessFileUrls, True)

        # 2. TELEMETRÍA (LABELS)
        fuente = QFont("Consolas", 11, QFont.Weight.Bold)
        self.label_g = QLabel("Costo Real (g): --")
        self.label_h = QLabel("Heurística (h): --")
        self.label_f = QLabel("Costo Total (f): --")

        for lbl in [self.label_g, self.label_h, self.label_f]:
            lbl.setFont(fuente)
            lbl.setStyleSheet("color: #2c3e50; background-color: #ecf0f1; padding: 10px; border: 1px solid #bdc3c7;")

        # 3. DISEÑO DE PROPORCIÓN (1/4 SUPERIOR)
        layout_principal = QVBoxLayout()

        # Contenedor de información
        layout_info = QVBoxLayout()
        layout_info.addWidget(self.label_g)
        layout_info.addWidget(self.label_h)
        layout_info.addWidget(self.label_f)

        # Usamos STRETCH para las proporciones:
        # El 1er número es el factor. 1 (info) + 3 (mapa) = 4 partes. Info ocupa 1/4.
        layout_principal.addLayout(layout_info, 1)
        layout_principal.addWidget(self.view, 3)

        # Botones
        layout_botones = QHBoxLayout()
        self.btn_reiniciar = QPushButton("Reiniciar")
        self.btn_siguiente = QPushButton("Siguiente Nodo")
        layout_botones.addWidget(self.btn_reiniciar)
        layout_botones.addWidget(self.btn_siguiente)
        layout_principal.addLayout(layout_botones)

        self.setLayout(layout_principal)

        self.btn_siguiente.clicked.connect(self.siguiente)
        self.btn_reiniciar.clicked.connect(self.reiniciar)

        self.actualizar_pantalla()

    def actualizar_pantalla(self):
        paso = self.datos_pasos[self.index]
        g, h = paso['g'], paso['h']

        # f(n) = g(n) + h(n) [cite: 894]
        self.label_g.setText(f"Costo Real (g): {g:.2f} m")
        self.label_h.setText(f"Heurística (h): {h:.2f} m")
        self.label_f.setText(f"Costo Total (f): {(g + h):.2f} m")

        ruta_abs = os.path.abspath(paso['ruta'])
        self.view.load(QUrl.fromLocalFile(ruta_abs))

    def siguiente(self):
        if self.index < len(self.datos_pasos) - 1:
            self.index += 1
            self.actualizar_pantalla()

    def reiniciar(self):
        self.index = 0
        self.actualizar_pantalla()