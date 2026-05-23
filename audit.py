from typing import Dict, Optional, List

class LogNode:
    """Nodo individual para la Lista Enlazada de Auditoría."""
    def __init__(self, timestamp: str, error_code: str, description: str):
        self.timestamp: str = timestamp  # Formato ISO 8601 (YYYY-MM-DDTHH:MM:SS)
        self.error_code: str = error_code
        self.description: str = description
        self.next: Optional['LogNode'] = None

    def to_dict(self) -> Dict[str, str]:
        """Serializa el nodo a un diccionario compatible con JSON."""
        return {
            "timestamp": self.timestamp,
            "error_code": self.error_code,
            "description": self.description
        }


class AuditLinkedList:
    """Implementación manual de Lista Enlazada para registro cronológico de eventos."""
    def __init__(self):
        self.head: Optional[LogNode] = None
        self.tail: Optional[LogNode] = None
        self.size: int = 0

    def append(self, timestamp: str, error_code: str, description: str) -> LogNode:
        """Agrega un nuevo log al final de la lista enlazada."""
        new_node = LogNode(timestamp, error_code, description)
        if not self.head:
            self.head = new_node
            self.tail = new_node
        else:
            if self.tail:
                self.tail.next = new_node
            self.tail = new_node
        self.size += 1
        return new_node

    def to_list(self) -> List[Dict[str, str]]:
        """Convierte toda la lista enlazada en una lista nativa de Python."""
        result = []
        curr = self.head
        while curr:
            result.append(curr.to_dict())
            curr = curr.next
        return result

    def clear(self):
        """Limpia todos los nodos de la lista enlazada."""
        self.head = None
        self.tail = None
        self.size = 0
