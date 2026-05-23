from typing import List, Dict, Optional

class BTreeNode:
    """Nodo de un Árbol B (Módulo 4: Indexación de Logs)."""
    def __init__(self, leaf: bool = True):
        self.is_leaf: bool = leaf
        self.keys: List[str] = []        # Lista de marcas de tiempo (Timestamps)
        self.values: List[List[Dict]] = []  # Lista de listas de logs, para soportar logs con idénticos timestamps
        self.children: List['BTreeNode'] = []  # Punteros a los nodos hijos


class BTree:
    """
    Implementación manual de un Árbol B de grado m para indexar logs en bloques.
    Usamos grado mínimo t = 2 (Orden m = 4).
    Cada nodo interno (excepto raíz) tiene al menos t-1 llaves y t hijos.
    Capacidad máxima de llaves: 2t - 1 = 3 llaves.
    Capacidad máxima de hijos: 2t = 4 hijos.
    """
    def __init__(self, t: int = 2):
        self.root: BTreeNode = BTreeNode(True)
        self.t: int = t  # Grado mínimo

    def insert(self, timestamp: str, log_data: Dict):
        """Inserta un nuevo log en el Árbol B usando su timestamp como clave."""
        root = self.root
        
        # Verificar si la clave ya existe para acumular logs en el mismo segundo
        existing_logs = self._search_key(root, timestamp)
        if existing_logs is not None:
            existing_logs.append(log_data)
            return

        # Si el nodo raíz está lleno, el árbol crece en altura
        if len(root.keys) == (2 * self.t) - 1:
            new_root = BTreeNode(False)
            self.root = new_root
            new_root.children.insert(0, root)
            self._split_child(new_root, 0, root)
            self._insert_non_full(new_root, timestamp, [log_data])
        else:
            self._insert_non_full(root, timestamp, [log_data])

    def _insert_non_full(self, x: BTreeNode, k: str, val: List[Dict]):
        i = len(x.keys) - 1
        if x.is_leaf:
            # Crear espacio para la nueva clave
            x.keys.append("")
            x.values.append([])
            while i >= 0 and k < x.keys[i]:
                x.keys[i + 1] = x.keys[i]
                x.values[i + 1] = x.values[i]
                i -= 1
            x.keys[i + 1] = k
            x.values[i + 1] = val
        else:
            while i >= 0 and k < x.keys[i]:
                i -= 1
            i += 1
            if len(x.children[i].keys) == (2 * self.t) - 1:
                self._split_child(x, i, x.children[i])
                if k > x.keys[i]:
                    i += 1
            self._insert_non_full(x.children[i], k, val)

    def _split_child(self, x: BTreeNode, i: int, y: BTreeNode):
        t = self.t
        z = BTreeNode(y.is_leaf)
        
        # Insertar el nuevo hijo en el nodo x
        x.children.insert(i + 1, z)
        
        # Subir la clave del medio de y a x
        x.keys.insert(i, y.keys[t - 1])
        x.values.insert(i, y.values[t - 1])

        # Asignar llaves y valores a z
        z.keys = y.keys[t : (2 * t) - 1]
        z.values = y.values[t : (2 * t) - 1]
        
        # Reducir llaves y valores de y
        y.keys = y.keys[0 : t - 1]
        y.values = y.values[0 : t - 1]

        # Si y no es hoja, transferir los hijos respectivos a z
        if not y.is_leaf:
            z.children = y.children[t : 2 * t]
            y.children = y.children[0 : t]

    def _search_key(self, x: BTreeNode, k: str) -> Optional[List[Dict]]:
        """Busca una clave en el árbol y retorna su lista de logs asociados."""
        i = 0
        while i < len(x.keys) and k > x.keys[i]:
            i += 1
        if i < len(x.keys) and k == x.keys[i]:
            return x.values[i]
        elif x.is_leaf:
            return None
        else:
            return self._search_key(x.children[i], k)

    def search_range(self, start_time: str, end_time: str) -> List[Dict]:
        """
        Busca todos los registros cuyos timestamps estén en el rango [start_time, end_time].
        Retorna la lista de logs encontrados, ordenada de manera cronológica.
        """
        results = []
        self._search_range_recursive(self.root, start_time, end_time, results)
        results.sort(key=lambda item: item['timestamp'])
        return results

    def _search_range_recursive(self, node: BTreeNode, start: str, end: str, results: List[Dict]):
        i = 0
        while i < len(node.keys):
            # Recorrer subárbol izquierdo si no es hoja
            if not node.is_leaf:
                self._search_range_recursive(node.children[i], start, end, results)
            
            # Procesar clave del nodo actual si cae en el rango
            k = node.keys[i]
            if start <= k <= end:
                results.extend(node.values[i])
            
            i += 1

        # Recorrer el último subárbol derecho si no es hoja
        if not node.is_leaf:
            self._search_range_recursive(node.children[i], start, end, results)

    def clear(self):
        """Reinicia el B-Tree."""
        self.root = BTreeNode(True)
