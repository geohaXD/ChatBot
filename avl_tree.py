from typing import Optional, List, Tuple
from chatbot import Chatbot

class AVLNode:
    """Nodo de un Árbol AVL (Módulo 2: Índice de Búsqueda Rápida)."""
    def __init__(self, key: str, chatbot_ref: Chatbot):
        self.key: str = key  # ID único del chatbot (ej. 'bot_calculo')
        self.chatbot_ref: Chatbot = chatbot_ref  # Referencia al objeto Chatbot en el Árbol N-ario
        self.left: Optional['AVLNode'] = None
        self.right: Optional['AVLNode'] = None
        self.height: int = 1


class AVLTree:
    """Implementación de un Árbol AVL balanceado por ID de Chatbot."""
    def __init__(self):
        self.root: Optional[AVLNode] = None

    def get_height(self, node: Optional[AVLNode]) -> int:
        if not node:
            return 0
        return node.height

    def get_balance(self, node: Optional[AVLNode]) -> int:
        if not node:
            return 0
        return self.get_height(node.left) - self.get_height(node.right)

    def rotate_right(self, y: AVLNode) -> AVLNode:
        """Rotación simple a la derecha."""
        x = y.left
        T2 = x.right

        # Rotar
        x.right = y
        y.left = T2

        # Actualizar alturas
        y.height = 1 + max(self.get_height(y.left), self.get_height(y.right))
        x.height = 1 + max(self.get_height(x.left), self.get_height(x.right))

        # Retornar nueva raíz
        return x

    def rotate_left(self, x: AVLNode) -> AVLNode:
        """Rotación simple a la izquierda."""
        y = x.right
        T2 = y.left

        # Rotar
        y.left = x
        x.right = T2

        # Actualizar alturas
        x.height = 1 + max(self.get_height(x.left), self.get_height(x.right))
        y.height = 1 + max(self.get_height(y.left), self.get_height(y.right))

        # Retornar nueva raíz
        return y

    def insert(self, key: str, chatbot_ref: Chatbot):
        """Inserta un nodo y balancea recursivamente el árbol AVL."""
        self.root = self._insert(self.root, key, chatbot_ref)

    def _insert(self, node: Optional[AVLNode], key: str, chatbot_ref: Chatbot) -> AVLNode:
        # 1. Inserción BST típica
        if not node:
            return AVLNode(key, chatbot_ref)

        if key < node.key:
            node.left = self._insert(node.left, key, chatbot_ref)
        elif key > node.key:
            node.right = self._insert(node.right, key, chatbot_ref)
        else:
            raise ValueError(f"Conflicto AVL: El ID de chatbot '{key}' ya está indexado en el AVL.")

        # 2. Actualizar altura del ancestro
        node.height = 1 + max(self.get_height(node.left), self.get_height(node.right))

        # 3. Obtener factor de balance
        balance = self.get_balance(node)

        # 4. Rebalancear si es necesario (4 casos)

        # Caso Izquierda-Izquierda
        if balance > 1 and key < node.left.key:
            return self.rotate_right(node)

        # Caso Derecha-Derecha
        if balance < -1 and key > node.right.key:
            return self.rotate_left(node)

        # Caso Izquierda-Derecha
        if balance > 1 and key > node.left.key:
            node.left = self.rotate_left(node.left)
            return self.rotate_right(node)

        # Caso Derecha-Izquierda
        if balance < -1 and key < node.right.key:
            node.right = self.rotate_right(node.right)
            return self.rotate_left(node)

        return node

    def delete(self, key: str):
        """Elimina un nodo y rebalancea el AVL."""
        self.root = self._delete(self.root, key)

    def _delete(self, node: Optional[AVLNode], key: str) -> Optional[AVLNode]:
        # 1. Eliminación típica en BST
        if not node:
            return node

        if key < node.key:
            node.left = self._delete(node.left, key)
        elif key > node.key:
            node.right = self._delete(node.right, key)
        else:
            # Nodo con un solo hijo o sin hijos
            if not node.left:
                temp = node.right
                node = None
                return temp
            elif not node.right:
                temp = node.left
                node = None
                return temp

            # Nodo con dos hijos: buscar el sucesor inorder
            temp = self._get_min_value_node(node.right)
            node.key = temp.key
            node.chatbot_ref = temp.chatbot_ref
            node.right = self._delete(node.right, temp.key)

        if not node:
            return node

        # 2. Actualizar altura del nodo actual
        node.height = 1 + max(self.get_height(node.left), self.get_height(node.right))

        # 3. Obtener factor de balance
        balance = self.get_balance(node)

        # 4. Rebalancear el árbol (4 casos)

        # Caso Izquierda-Izquierda
        if balance > 1 and self.get_balance(node.left) >= 0:
            return self.rotate_right(node)

        # Caso Izquierda-Derecha
        if balance > 1 and self.get_balance(node.left) < 0:
            node.left = self.rotate_left(node.left)
            return self.rotate_right(node)

        # Caso Derecha-Derecha
        if balance < -1 and self.get_balance(node.right) <= 0:
            return self.rotate_left(node)

        # Caso Derecha-Izquierda
        if balance < -1 and self.get_balance(node.right) > 0:
            node.right = self.rotate_right(node.right)
            return self.rotate_left(node)

        return node

    def _get_min_value_node(self, node: AVLNode) -> AVLNode:
        curr = node
        while curr.left:
            curr = curr.left
        return curr

    def find(self, key: str) -> Tuple[Optional[Chatbot], List[str]]:
        """
        Busca un chatbot por ID en el árbol AVL en tiempo O(log N).
        Retorna:
          1. La referencia al objeto Chatbot (o None si no se encuentra).
          2. La lista de IDs de los nodos visitados (ruta de búsqueda).
        """
        visited = []
        curr = self.root
        while curr:
            visited.append(curr.key)
            if key == curr.key:
                return curr.chatbot_ref, visited
            elif key < curr.key:
                curr = curr.left
            else:
                curr = curr.right
        return None, visited

    def clear(self):
        """Limpia el árbol AVL."""
        self.root = None
