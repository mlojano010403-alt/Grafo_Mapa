import osmnx as ox
import folium
import heapq
import math
import time
import networkx as nx

# ==============================
# CLASES POO
# ==============================

class Nodo:
    def __init__(self, nombre):
        self.nombre = nombre
        self.hijos = []

    def agregar_hijo(self, nodo, costo=1):
        self.hijos.append((nodo.nombre, costo))

# ==============================
# A*
# ==============================

def astar(inicio, meta, grafo, heuristicas):
    abiertos = [(heuristicas[inicio], 0, inicio, [inicio])]
    cerrados = set()
    explorados = []

    while abiertos:
        f, g, actual, camino = heapq.heappop(abiertos)
        explorados.append(actual)

        if actual == meta:
            return camino, g, explorados

        if actual in cerrados:
            continue

        cerrados.add(actual)

        for vecino, costo in grafo.get(actual, []):
            if vecino in cerrados:
                continue

            nuevo_g = g + costo
            nuevo_f = nuevo_g + heuristicas.get(vecino, 0)

            heapq.heappush(abiertos, (nuevo_f, nuevo_g, vecino, camino + [vecino]))

    return None, float("inf"), explorados

# ==============================
# BFS (ciega)
# ==============================

def bfs(inicio, meta, grafo):
    from collections import deque
    cola = deque([(inicio, [inicio])])
    visitados = set()
    explorados = []

    while cola:
        nodo, camino = cola.popleft()
        explorados.append(nodo)

        if nodo == meta:
            return camino, explorados

        if nodo in visitados:
            continue

        visitados.add(nodo)

        for vecino, _ in grafo.get(nodo, []):
            cola.append((vecino, camino + [vecino]))

    return None, explorados

# ==============================
# 1. GRAFO
# ==============================

G = ox.graph_from_address("Cuenca, Ecuador", dist=1000, network_type="drive")

origen = (-2.9001, -79.0059)
destino = (-2.9050, -79.0000)

nodo_origen = ox.distance.nearest_nodes(G, origen[1], origen[0])
nodo_destino = ox.distance.nearest_nodes(G, destino[1], destino[0])

# ==============================
# 2. CONVERTIR A POO
# ==============================

nodos = {}
for node_id in G.nodes:
    nodos[node_id] = Nodo(node_id)

for u, v, data in G.edges(data=True):
    costo = data.get("length", 1)
    nodos[u].agregar_hijo(nodos[v], costo)

grafo_simple = {n: nodos[n].hijos for n in nodos}

# ==============================
# 3. HEURÍSTICA MANHATTAN
# ==============================

heuristicas = {}

x_dest, y_dest = G.nodes[nodo_destino]['x'], G.nodes[nodo_destino]['y']

for node_id in G.nodes:
    x, y = G.nodes[node_id]['x'], G.nodes[node_id]['y']
    heuristicas[node_id] = abs(x - x_dest) + abs(y - y_dest)

# ==============================
# 4. COMPARACIÓN DE TIEMPOS
# ==============================

# A*
inicio_t = time.time()
camino_astar, costo_astar, explorados_astar = astar(
    nodo_origen, nodo_destino, grafo_simple, heuristicas)
tiempo_astar = time.time() - inicio_t

# Dijkstra
inicio_t = time.time()
ruta_dijkstra = nx.shortest_path(G, nodo_origen, nodo_destino, weight='length')
tiempo_dijkstra = time.time() - inicio_t

# BFS
inicio_t = time.time()
camino_bfs, explorados_bfs = bfs(nodo_origen, nodo_destino, grafo_simple)
tiempo_bfs = time.time() - inicio_t

print("=== TIEMPOS ===")
print(f"A*: {tiempo_astar:.4f} s")
print(f"Dijkstra: {tiempo_dijkstra:.4f} s")
print(f"BFS: {tiempo_bfs:.4f} s")

# ==============================
# 5. VISUALIZACIÓN
# ==============================

coords_ruta = [(G.nodes[n]['y'], G.nodes[n]['x']) for n in camino_astar]
# ==============================
# 5. VISUALIZACIÓN INTERACTIVA
# ==============================

from folium import Element

# Ruta
coords_ruta = [(G.nodes[n]['y'], G.nodes[n]['x']) for n in camino_astar]

# Nodos explorados (coordenadas)
explorados_coords = [
    (G.nodes[n]['y'], G.nodes[n]['x']) for n in explorados_astar
]

m = folium.Map(location=coords_ruta[0], zoom_start=15)

# Ruta final
folium.PolyLine(coords_ruta, color="red", weight=5).add_to(m)

# Origen y destino
folium.Marker(coords_ruta[0], tooltip="Origen",
              icon=folium.Icon(color="green")).add_to(m)

folium.Marker(coords_ruta[-1], tooltip="Destino",
              icon=folium.Icon(color="red")).add_to(m)

# ==============================
# JAVASCRIPT PARA ANIMACIÓN
# ==============================

js_code = f"""
<script>
var map = {m.get_name()};

// Lista de nodos explorados
var puntos = {explorados_coords};

// Índice actual
var index = 0;
var markers = [];

// Siguiente paso
function siguientePaso() {{
    if (index < puntos.length) {{
        var punto = puntos[index];
        var marker = L.circleMarker(punto, {{
            radius: 4,
            color: 'blue'
        }}).addTo(map);
        markers.push(marker);
        index++;
    }}
}}

// Reiniciar
function reiniciar() {{
    for (var i = 0; i < markers.length; i++) {{
        map.removeLayer(markers[i]);
    }}
    markers = [];
    index = 0;
}}
</script>
"""

# ==============================
# BOTONES
# ==============================

html_buttons = """
<div style="
position: fixed;
top: 50px;
left: 50px;
z-index:9999;
background:white;
padding:10px;
border-radius:8px;
box-shadow:2px 2px 6px rgba(0,0,0,0.3);
">

<button onclick="siguientePaso()" style="margin:5px;">
▶️ Siguiente paso
</button>

<button onclick="reiniciar()" style="margin:5px;">
🔄 Reiniciar
</button>

</div>
"""

# Insertar en el mapa
m.get_root().html.add_child(Element(js_code))
m.get_root().html.add_child(Element(html_buttons))

# Guardar
m.save("visualizacion_interactiva.html")

print("Mapa interactivo generado: visualizacion_interactiva.html")