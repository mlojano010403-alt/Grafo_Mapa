from collections import deque

class BFS:
    def __init__(self, grafo):
        self.grafo = grafo

    def buscar(self, inicio, meta):
        cola = deque([(inicio, [inicio])])
        visitados = set()

        while cola:
            actual, camino = cola.popleft()

            if actual == meta:
                return camino

            if actual not in visitados:
                visitados.add(actual)

                for vecino, _ in self.grafo[actual]:
                    cola.append((vecino, camino + [vecino]))

        return None