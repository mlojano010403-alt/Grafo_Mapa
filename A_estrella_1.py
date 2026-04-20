import os
import osmnx as ox
import folium
import heapq

# ==============================
# ESTRUCTURA DE DATOS (POO)
# ==============================
class Arista:
    def __init__(self, padre, hijo, costo):
        self.padre = padre
        self.hijo = hijo
        self.costo = costo

class Nodo:
    def __init__(self, nombre, heuristica=0):
        self.nombre = nombre
        self.heuristica = heuristica
        self.hijos = []
        self.padres = []

    def agregar_hijo(self, nodo_destino, costo=1):
        nueva_arista = Arista(self, nodo_destino, costo)
        self.hijos.append(nueva_arista)
        nodo_destino.padres.append(nueva_arista)

    def __lt__(self, otro):
        # Necesario para el desempate en la cola de prioridad (heapq)
        return self.nombre < otro.nombre

# ==============================
# LÓGICA DEL ALGORITMO A*
# ==============================
class AEstrella:
    def __init__(self):
        print("Descargando mapa de Cuenca...")
        self.origen_coords = (-2.9001, -79.0059)
        self.destino_coords = (-2.9050, -79.0000)

        # Configuración del grafo de la ciudad
        self.G = ox.graph_from_address("Cuenca, Ecuador", dist=1000, network_type="drive")
        self.id_origen = ox.distance.nearest_nodes(self.G, self.origen_coords[1], self.origen_coords[0])
        self.id_destino = ox.distance.nearest_nodes(self.G, self.destino_coords[1], self.destino_coords[0])

        self.nodos_obj = {}
        self._construir_grafo_objetos()

    def _construir_grafo_objetos(self):
        """Mapea el grafo de OSMnx a nuestra estructura de objetos Nodo."""
        x_dest = self.G.nodes[self.id_destino]['x']
        y_dest = self.G.nodes[self.id_destino]['y']

        # Crear objetos Nodo con h(n) calculada
        for node_id, data in self.G.nodes(data=True):
            # Usamos distancia Manhattan como heurística admisible
            h = abs(data['x'] - x_dest) + abs(data['y'] - y_dest)
            self.nodos_obj[node_id] = Nodo(node_id, heuristica=h)

        # Establecer conexiones (Aristas)
        for u, v, data in self.G.edges(data=True):
            costo = data.get("length", 1)
            if u in self.nodos_obj and v in self.nodos_obj:
                self.nodos_obj[u].agregar_hijo(self.nodos_obj[v], costo)

    def ejecutar_astar(self):
        """Ejecuta la búsqueda y retorna la ruta óptima."""
        nodo_ini = self.nodos_obj[self.id_origen]
        nodo_fin = self.nodos_obj[self.id_destino]

        # Estructura de la cola: (f, g, nodo_objeto, lista_de_objetos_camino)
        abiertos = [(nodo_ini.heuristica, 0, nodo_ini, [nodo_ini])]
        cerrados = set()
        historial = []

        while abiertos:
            f, g, actual, camino = heapq.heappop(abiertos)

            if actual.nombre in cerrados:
                continue

            cerrados.add(actual.nombre)

            # Guardamos el estado para la generación selectiva de mapas
            historial.append({
                "actual": actual.nombre,
                "g": g,
                "camino_nodos": camino
            })

            if actual.nombre == nodo_fin.nombre:
                return [n.nombre for n in camino], g, historial

            for arista in actual.hijos:
                vecino = arista.hijo
                if vecino.nombre in cerrados:
                    continue

                nuevo_g = g + arista.costo
                nuevo_f = nuevo_g + vecino.heuristica
                heapq.heappush(abiertos, (nuevo_f, nuevo_g, vecino, camino + [vecino]))

        return None, float("inf"), historial

    def generar_mapas(self, historial, camino):
        datos_para_visor = [] # Cambiamos de una lista de strings a una de diccionarios
        os.makedirs("mapas", exist_ok=True)

        nodos_ruta_set = set(camino)
        # Coordenadas de la ruta completa para la línea verde estática
        coords_total = [(self.G.nodes[n]['y'], self.G.nodes[n]['x']) for n in camino]
        contador = 0

        for paso in historial:
            id_actual = paso["actual"]

            # Solo procesamos si el nodo actual está en la ruta final
            if id_actual in nodos_ruta_set:
                lat = self.G.nodes[id_actual]['y']
                lon = self.G.nodes[id_actual]['x']

                # Cambia esto en tu función generar_mapas
                m = folium.Map(
                    location=(lat, lon),
                    zoom_start=17,
                    tiles='CartoDB positron' # Mapa claro y minimalista
                )

                # 1. Dibujamos la ruta verde completa de fondo
                folium.PolyLine(coords_total, color="green", weight=5, opacity=0.3).add_to(m)

                # 2. Dibujamos la línea azul que representa el avance real
                indice_actual = camino.index(id_actual)
                coords_recorrido = coords_total[:indice_actual + 1]
                folium.PolyLine(coords_recorrido, color="blue", weight=7, opacity=1).add_to(m)

                # 3. Ponemos el marcador del coche
                folium.Marker(
                    location=(lat, lon),
                    icon=folium.Icon(color='blue', icon='car', prefix='fa')
                ).add_to(m)

                filename = f"mapas/paso_{contador}.html"
                m.save(filename)

                # --- EL CAMBIO CLAVE ESTÁ AQUÍ ---
                # Obtenemos h(n) desde el objeto Nodo
                h_val = self.nodos_obj[id_actual].heuristica

                # Guardamos el "paquete" de datos para el visor
                datos_para_visor.append({
                    'ruta': filename,
                    'g': paso['g'], # Costo real acumulado
                    'h': h_val      # Estimación heurística al objetivo
                })
                contador += 1

        print(f"✅ Se generaron {len(datos_para_visor)} pasos con telemetría.")
        return datos_para_visor