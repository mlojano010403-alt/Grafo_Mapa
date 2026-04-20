import os
from PyQt6.QtWidgets import QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QFrame
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtCore import QUrl, Qt
from PyQt6.QtWebEngineCore import QWebEngineSettings
from PyQt6.QtGui import QFont


class VisorMapas(QWidget):
    def __init__(self, buscador):
        super().__init__()
        self.buscador = buscador
        self.index = 0
        self.datos_pasos = []

        self.setWindowTitle("IA Navigator - Telemetría en Tiempo Real")
        self.resize(1200, 800)

        # =====================================================
        # CONTENEDOR SUPERIOR
        # =====================================================
        self.container_superior = QFrame()
        self.container_superior.setStyleSheet("""
            background-color: #ffffff;
            border-bottom: 1px solid #dcdde1;
        """)

        layout_superior = QHBoxLayout(self.container_superior)
        layout_superior.setContentsMargins(15, 15, 15, 15)
        layout_superior.setSpacing(12)

        # -----------------------------------------------------
        # COSTOS + HEURÍSTICAS (3 COLUMNAS)
        # -----------------------------------------------------
        fuente_datos = QFont("Consolas", 10, QFont.Weight.Bold)

        estilo_label = """
            color: #2f3640;
            background-color: #f5f6fa;
            border: 1px solid #dcdde1;
            padding: 12px;
            border-radius: 6px;
        """

        self.label_g = QLabel("g(n): --")
        self.label_h = QLabel("h(n): --")
        self.label_f = QLabel("f(n): --")

        for lbl in [self.label_g, self.label_h, self.label_f]:
            lbl.setFont(fuente_datos)
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl.setStyleSheet(estilo_label)
            lbl.setMinimumHeight(55)

        # Ocupan 3 columnas
        # 3 columnas de costos
        layout_superior.addWidget(self.label_g, 1)
        layout_superior.addWidget(self.label_h, 1)
        layout_superior.addWidget(self.label_f, 1)





        # -----------------------------------------------------
        # ESPACIO LIBRE + COMBOBOX A LA DERECHA
        # -----------------------------------------------------
        # espacio flexible
        layout_superior.addSpacing(20)

        self.combo_metodo = QComboBox()
        self.combo_metodo.addItems([
            "A*",
            "Costo Uniforme",
            "Best-First",
            "BFS"
        ])

        self.combo_metodo.setMinimumHeight(45)
        self.combo_metodo.setMinimumWidth(220)

        self.combo_metodo.setStyleSheet("""
            QComboBox{
                font-size: 13px;
                padding: 8px;
                border: 1px solid #3498db;
                border-radius: 6px;
                background: white;
            }
        """)

        # ComboBox visible
        self.combo_metodo.setMinimumWidth(230)
        self.combo_metodo.setMaximumWidth(260)

        layout_superior.addWidget(self.combo_metodo, 0)

        # =====================================================
        # MAPA
        # =====================================================
        self.view = QWebEngineView()

        agente = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
        self.view.page().profile().setHttpUserAgent(agente)

        self.view.settings().setAttribute(
            QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls,
            True
        )

        # =====================================================
        # BOTONES
        # =====================================================
        self.btn_ejecutar = QPushButton("CALCULAR RUTA")
        self.btn_ejecutar.setStyleSheet("""
            background-color: #27ae60;
            color: white;
            padding: 12px;
            font-weight: bold;
            border-radius: 5px;
        """)

        self.btn_siguiente = QPushButton("SIGUIENTE NODO >")
        self.btn_siguiente.setEnabled(False)
        self.btn_siguiente.setStyleSheet("""
            padding: 12px;
            font-weight: bold;
        """)

        layout_btns = QHBoxLayout()
        layout_btns.addWidget(self.btn_ejecutar)
        layout_btns.addWidget(self.btn_siguiente)

        # =====================================================
        # LAYOUT PRINCIPAL
        # =====================================================
        layout_principal = QVBoxLayout(self)
        layout_principal.addWidget(self.container_superior, 0)
        layout_principal.addWidget(self.view, 1)
        layout_principal.addLayout(layout_btns)

        # Conexiones
        self.btn_ejecutar.clicked.connect(self.iniciar_simulacion)
        self.btn_siguiente.clicked.connect(self.avanzar)

    # =====================================================
    # FUNCIONES
    # =====================================================
    def iniciar_simulacion(self):
        metodo = self.combo_metodo.currentText()
        camino, costo, historial = self.buscador.ejecutar_busqueda(metodo)

        if camino:
            self.datos_pasos = self.buscador.generar_mapas(historial, camino)
            self.index = 0
            self.btn_siguiente.setEnabled(True)
            self.actualizar_paso()

    def actualizar_paso(self):
        if not self.datos_pasos:
            return

        paso = self.datos_pasos[self.index]
        g, h = paso['g'], paso['h']

        self.label_g.setText(f"g(n): {g:.2f} m")
        self.label_h.setText(f"h(n): {h:.2f} m")
        self.label_f.setText(f"f(n): {(g+h):.2f} m")

        self.view.load(QUrl.fromLocalFile(os.path.abspath(paso['ruta'])))

    def avanzar(self):
        if self.index < len(self.datos_pasos) - 1:
            self.index += 1
            self.actualizar_paso()