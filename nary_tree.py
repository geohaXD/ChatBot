from typing import Dict, Optional
from chatbot import Chatbot

class NaryNode:
    """Nodo de un Árbol N-ario (Módulo 1: Directorio Jerárquico)."""
    def __init__(self, name: str, is_category: bool = True, chatbot: Optional[Chatbot] = None, parent: Optional['NaryNode'] = None):
        self.name: str = name
        self.is_category: bool = is_category
        self.parent: Optional['NaryNode'] = parent
        self.children: Dict[str, 'NaryNode'] = {}  # Acceso rápido O(1) por nombre de categoría
        self.chatbot: Optional[Chatbot] = chatbot  # Referencia al bot si es nodo hoja (is_category = False)

    def add_child(self, name: str, is_category: bool = True, chatbot: Optional[Chatbot] = None) -> 'NaryNode':
        """Agrega un nuevo nodo hijo en el árbol N-ario."""
        if name in self.children:
            tipo = "categoría" if self.children[name].is_category else "chatbot"
            raise ValueError(f"Ya existe un/a {tipo} llamado/a '{name}' en la categoría actual '{self.name}'.")
        
        new_node = NaryNode(name, is_category=is_category, chatbot=chatbot, parent=self)
        self.children[name] = new_node
        return new_node

    def remove_child(self, name: str):
        """Elimina un nodo hijo directo por su nombre."""
        if name in self.children:
            # Desvincular el parent del hijo para evitar referencias circulares
            self.children[name].parent = None
            del self.children[name]
        else:
            raise KeyError(f"No existe ningún elemento '{name}' dentro de la categoría '{self.name}'.")

    def get_path(self) -> str:
        """Obtiene la ruta absoluta del nodo en formato /Raiz/Categoria1/Nombre."""
        path_list = []
        curr = self
        while curr:
            path_list.append(curr.name)
            curr = curr.parent
        path_list.reverse()
        if len(path_list) > 1:
            return "/" + "/".join(path_list)
        return f"/{path_list[0]}"
