import os

import osmnx as ox
import folium
import heapq
from branca.element import Figure
from branca.element import Figure
import folium
import os



class AEstrella:

    def __init__(self):
        print("Descargando mapa...")
        self.G = ox.graph_from_address("Cuenca, Ecuador", dist=1000, network_type="drive")

        self.origen = (-2.9001, -79.0059)
        self.destino = (-2.9050, -79.0000)

        self.nodo_origen = ox.distance.nearest_nodes(self.G, self.origen[1], self.origen[0])
        self.nodo_destino = ox.distance.nearest_nodes(self.G, self.destino[1], self.destino[0])

        self.grafo = self.crear_grafo()
        self.heuristicas = self.calcular_heuristica()

    # ==============================
    # CREAR GRAFO SIMPLE
    # ==============================
    def crear_grafo(self):
        grafo_simple = {}

        for u, v, data in self.G.edges(data=True):
            costo = data.get("length", 1)
            grafo_simple.setdefault(u, []).append((v, costo))

        return grafo_simple

    # ==============================
    # HEURÍSTICA
    # ==============================
    def calcular_heuristica(self):
        heuristicas = {}

        x_dest = self.G.nodes[self.nodo_destino]['x']
        y_dest = self.G.nodes[self.nodo_destino]['y']

        for node in self.G.nodes:
            x = self.G.nodes[node]['x']
            y = self.G.nodes[node]['y']
            heuristicas[node] = abs(x - x_dest) + abs(y - y_dest)

        return heuristicas

    # ==============================
    # A*
    # ==============================
    def ejecutar_astar(self):
        abiertos = [(self.heuristicas[self.nodo_origen], 0, self.nodo_origen, [self.nodo_origen])]
        cerrados = set()
        historial = []

        while abiertos:
            f, g, actual, camino = heapq.heappop(abiertos)

            if actual in cerrados:
                continue

            cerrados.add(actual)

            frontera = [nodo for (_, _, nodo, _) in abiertos]

            historial.append({
                "actual": actual,
                "g": g,
                "h": self.heuristicas[actual],
                "f": f,
                "frontera": frontera.copy(),
                "cerrados": list(cerrados)
            })

            if actual == self.nodo_destino:
                return camino, g, historial

            for vecino, costo in self.grafo.get(actual, []):
                if vecino in cerrados:
                    continue

                nuevo_g = g + costo
                nuevo_f = nuevo_g + self.heuristicas.get(vecino, 0)

                heapq.heappush(abiertos, (nuevo_f, nuevo_g, vecino, camino + [vecino]))

        return None, float("inf"), historial

    # ==============================
    # GENERAR MAPAS
    # ==============================
    def generar_mapas(self, historial, camino):


        mapas = []
        os.makedirs("mapas", exist_ok=True)

        for i, paso in enumerate(historial):

            nodo = paso["actual"]

            lat = self.G.nodes[nodo]['y']
            lon = self.G.nodes[nodo]['x']

            m = folium.Map(location=(lat, lon), zoom_start=17)

            # ==============================
            # 🔵 NODOS CERRADOS
            # ==============================
            for n in paso["cerrados"]:
                folium.CircleMarker(
                    location=(self.G.nodes[n]['y'], self.G.nodes[n]['x']),
                    radius=4,
                    color="blue",
                    fill=True,
                    fill_opacity=0.7
                ).add_to(m)

            # ==============================
            # 🟠 FRONTERA
            # ==============================
            for n in paso["frontera"]:
                folium.CircleMarker(
                    location=(self.G.nodes[n]['y'], self.G.nodes[n]['x']),
                    radius=6,
                    color="orange",
                    fill=True,
                    fill_opacity=0.9
                ).add_to(m)

            # ==============================
            # 🔴 NODO ACTUAL
            # ==============================
            folium.CircleMarker(
                location=(lat, lon),
                radius=8,
                color="red",
                fill=True,
                fill_opacity=1,
                popup=f"g={paso['g']} h={paso['h']} f={paso['f']}"
            ).add_to(m)

            # ==============================
            # 🟢 RUTA FINAL
            # ==============================
            coords_ruta = [
                (self.G.nodes[n]['y'], self.G.nodes[n]['x'])
                for n in camino
            ]

            folium.PolyLine(
                coords_ruta,
                color="green",
                weight=5
            ).add_to(m)

            # ==============================
            # GUARDAR
            # ==============================
            filename = f"mapas/mapa_{i}.html"
            m.save(filename)
            mapas.append(filename)

        return mapas