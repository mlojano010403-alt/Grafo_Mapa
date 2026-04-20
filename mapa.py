
import osmnx as ox
import folium
import heapq
import math

# ==============================
# CLASES POO
# ==============================

class Nodo:
    def __init__(self, nombre):
        self.nombre = nombre
        self.hijos = []
        self.padres = []

    def agregar_hijo(self, nodo, costo=1):
        arista = Arista(self, nodo, costo)
        self.hijos.append(arista)
        nodo.padres.append(arista)

class Arista:
    def __init__(self, padre, hijo, costo):
        self.padre = padre
        self.hijo = hijo
        self.costo = costo

# ==============================
# A* IMPLEMENTADO POR TI
# ==============================

def busqueda_a_estrella(inicio, meta, grafo, heuristicas):
    lista_abierta = [(heuristicas[inicio], 0, inicio, [inicio])]
    lista_cerrada = set()

    while lista_abierta:
        f, g, actual, camino = heapq.heappop(lista_abierta)

        if actual == meta:
            return camino, g

        if actual in lista_cerrada:
            continue

        lista_cerrada.add(actual)

        for vecino, costo in grafo.get(actual, []):
            if vecino in lista_cerrada:
                continue

            nuevo_g = g + costo
            h = heuristicas.get(vecino, 0)
            nuevo_f = nuevo_g + h

            heapq.heappush(lista_abierta, (nuevo_f, nuevo_g, vecino, camino + [vecino]))

    return None, float("inf")

# ==============================
# 1. CREAR GRAFO REAL
# ==============================

G = ox.graph_from_address("Cuenca, Ecuador", dist=1000, network_type="drive")

# ==============================
# 2. COORDENADAS
# ==============================

origen = (-2.9001, -79.0059)
destino = (-2.9050, -79.0000)

# ==============================
# 3. NODOS MÁS CERCANOS
# ==============================

nodo_origen = ox.distance.nearest_nodes(G, origen[1], origen[0])
nodo_destino = ox.distance.nearest_nodes(G, destino[1], destino[0])

# ==============================
# 4. CONVERTIR A POO
# ==============================

nodos = {}

# Crear nodos
for node_id in G.nodes:
    nodos[node_id] = Nodo(node_id)

# Crear aristas
for u, v, data in G.edges(data=True):
    costo = data.get("length", 1)
    nodos[u].agregar_hijo(nodos[v], costo)

# ==============================
# 5. GRAFO SIMPLE (para A*)
# ==============================

grafo_simple = {
    nodo_id: [(arista.hijo.nombre, arista.costo) for arista in nodo.hijos]
    for nodo_id, nodo in nodos.items()
}

# ==============================
# 6. HEURÍSTICA (distancia euclidiana)
# ==============================

heuristicas = {}

x_dest, y_dest = G.nodes[nodo_destino]['x'], G.nodes[nodo_destino]['y']

for node_id in G.nodes:
    x, y = G.nodes[node_id]['x'], G.nodes[node_id]['y']
    heuristicas[node_id] = math.sqrt((x - x_dest)**2 + (y - y_dest)**2)

# ==============================
# 7. EJECUTAR A*
# ==============================

camino, costo = busqueda_a_estrella(
    inicio=nodo_origen,
    meta=nodo_destino,
    grafo=grafo_simple,
    heuristicas=heuristicas
)

print("Distancia total (metros):", costo)

# ==============================
# 8. CONVERTIR A COORDENADAS
# ==============================

coordenadas_ruta = [(G.nodes[n]['y'], G.nodes[n]['x']) for n in camino]

# ==============================
# 9. VISUALIZAR
# ==============================

m = folium.Map(location=coordenadas_ruta[0], zoom_start=15)

folium.PolyLine(coordenadas_ruta, color="red", weight=5).add_to(m)

folium.Marker(coordenadas_ruta[0], tooltip="Origen",
              icon=folium.Icon(color="green")).add_to(m)

folium.Marker(coordenadas_ruta[-1], tooltip="Destino",
              icon=folium.Icon(color="red")).add_to(m)

# Guardar
m.save("ruta_astar_poo.html")

print("Mapa generado: ruta_astar_poo.html")