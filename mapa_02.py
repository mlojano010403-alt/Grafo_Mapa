import osmnx as ox
import folium
import heapq
import time
from folium import Element

# ==============================
# A* CON HISTORIAL
# ==============================

def astar_detallado(inicio, meta, grafo, heuristicas):
    abiertos = [(heuristicas[inicio], 0, inicio, [inicio])]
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
            "h": heuristicas[actual],
            "f": f,
            "frontera": frontera.copy(),
            "cerrados": list(cerrados)
        })

        if actual == meta:
            return camino, g, historial

        for vecino, costo in grafo.get(actual, []):
            if vecino in cerrados:
                continue

            nuevo_g = g + costo
            nuevo_f = nuevo_g + heuristicas.get(vecino, 0)

            heapq.heappush(abiertos, (nuevo_f, nuevo_g, vecino, camino + [vecino]))

    return None, float("inf"), historial


# ==============================
# 1. GRAFO REAL
# ==============================

print("Descargando mapa...")
G = ox.graph_from_address("Cuenca, Ecuador", dist=1000, network_type="drive")

origen = (-2.9001, -79.0059)
destino = (-2.9050, -79.0000)

nodo_origen = ox.distance.nearest_nodes(G, origen[1], origen[0])
nodo_destino = ox.distance.nearest_nodes(G, destino[1], destino[0])

# ==============================
# 2. GRAFO SIMPLE
# ==============================

grafo_simple = {}

for u, v, data in G.edges(data=True):
    costo = data.get("length", 1)
    grafo_simple.setdefault(u, []).append((v, costo))

# ==============================
# 3. HEURÍSTICA
# ==============================

heuristicas = {}
x_dest, y_dest = G.nodes[nodo_destino]['x'], G.nodes[nodo_destino]['y']

for node in G.nodes:
    x, y = G.nodes[node]['x'], G.nodes[node]['y']
    heuristicas[node] = abs(x - x_dest) + abs(y - y_dest)

# ==============================
# 4. EJECUTAR A*
# ==============================

t0 = time.time()
camino, costo, historial = astar_detallado(
    nodo_origen, nodo_destino, grafo_simple, heuristicas)
t = time.time() - t0

print(f"A* tiempo: {t:.4f}s | costo: {costo}")

# ==============================
# 5. MAPA BASE
# ==============================

coords_ruta = [(G.nodes[n]['y'], G.nodes[n]['x']) for n in camino]

m = folium.Map(location=coords_ruta[0], zoom_start=15)

# Ruta final
folium.PolyLine(coords_ruta, color="green", weight=5).add_to(m)

# ==============================
# 6. PREPARAR DATOS PARA JS
# ==============================

def coord(n):
    return (G.nodes[n]['y'], G.nodes[n]['x'])

historial_js = []

for paso in historial:
    historial_js.append({
        "actual": coord(paso["actual"]),
        "g": paso["g"],
        "h": paso["h"],
        "f": paso["f"],
        "frontera": [coord(n) for n in paso["frontera"]],
        "cerrados": [coord(n) for n in paso["cerrados"]]
    })

# ==============================
# 7. JAVASCRIPT FUNCIONAL
# ==============================

map_id = m.get_name()

js_code = f"""
<script>

document.addEventListener("DOMContentLoaded", function() {{

    var map = {map_id};
    var pasos = {historial_js};
    var index = 0;

    var capa_actual = null;
    var capa_frontera = [];
    var capa_cerrados = [];

    function limpiarCapas() {{

        if (capa_actual) {{
            map.removeLayer(capa_actual);
        }}

        capa_frontera.forEach(m => map.removeLayer(m));
        capa_cerrados.forEach(m => map.removeLayer(m));

        capa_frontera = [];
        capa_cerrados = [];
    }}

    window.siguientePaso = function() {{

        if (index >= pasos.length) return;

        limpiarCapas();

        var paso = pasos[index];

        capa_actual = L.circleMarker(paso.actual, {{
            radius: 7,
            color: 'red'
        }}).addTo(map).bindPopup(
            "g: " + paso.g + " h: " + paso.h + " f: " + paso.f
        );

        paso.frontera.forEach(p => {{
            var m = L.circleMarker(p, {{
                radius: 5,
                color: 'orange'
            }}).addTo(map);
            capa_frontera.push(m);
        }});

        paso.cerrados.forEach(p => {{
            var m = L.circleMarker(p, {{
                radius: 4,
                color: 'blue'
            }}).addTo(map);
            capa_cerrados.push(m);
        }});

        index++;
    }}

    window.reiniciar = function() {{
        limpiarCapas();
        index = 0;
    }}

    window.autoplay = function() {{
        var intervalo = setInterval(function() {{
            if (index >= pasos.length) {{
                clearInterval(intervalo);
            }} else {{
                siguientePaso();
            }}
        }}, 400);
    }}

}});
</script>
"""

# ==============================
# 8. BOTONES
# ==============================

html_buttons = """
<div style="
position: fixed;
top: 50px;
left: 50px;
z-index:9999;
background:white;
padding:12px;
border-radius:10px;
box-shadow:2px 2px 8px rgba(0,0,0,0.3);
">

<button onclick="siguientePaso()">Paso</button><br><br>
<button onclick="autoplay()">Auto</button><br><br>
<button onclick="reiniciar()">Reiniciar</button>

</div>
"""

# ==============================
# 9. AGREGAR Y GUARDAR
# ==============================

m.get_root().html.add_child(Element(js_code))
m.get_root().html.add_child(Element(html_buttons))

m.save("visualizacion_final.html")

print("Mapa generado: visualizacion_final.html")