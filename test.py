import osmnx as ox
import networkx as nx
import folium

# 1. Grafo
G = ox.graph_from_address("Cuenca, Ecuador", dist=1000, network_type="drive")

# 2. Coordenadas
origen = (-2.9001, -79.0059)
destino = (-2.9050, -79.0000)

# 3. Nodos
nodo_origen = ox.distance.nearest_nodes(G, origen[1], origen[0])
nodo_destino = ox.distance.nearest_nodes(G, destino[1], destino[0])

# 4. RUTA (esto te faltaba 🔥)
ruta = nx.astar_path(G, nodo_origen, nodo_destino, weight='length')

# 5. Convertir a coordenadas
coordenadas_ruta = [(G.nodes[n]['y'], G.nodes[n]['x']) for n in ruta]

# 6. Mapa
m = folium.Map(location=coordenadas_ruta[0], zoom_start=15)

folium.PolyLine(coordenadas_ruta, color="red", weight=5).add_to(m)

folium.Marker(coordenadas_ruta[0], tooltip="Origen", icon=folium.Icon(color="green")).add_to(m)
folium.Marker(coordenadas_ruta[-1], tooltip="Destino", icon=folium.Icon(color="red")).add_to(m)

# 7. Guardar
m.save("ruta.html")

print("Mapa generado: ruta.html")