from typing import Optional, Dict

class DecisionNode:
    """
    Nodo de un Árbol Binario de Toma de Decisiones de Prompt (Módulo 3).
    Si es un nodo interno, contiene una 'question' (pregunta de contexto).
    Si es una hoja, contiene un 'suffix' (sufijo del prompt).
    """
    def __init__(self, question: Optional[str] = None, suffix: Optional[str] = None):
        self.question: Optional[str] = question  # Pregunta de contexto (Nodo interno)
        self.suffix: Optional[str] = suffix      # Sufijo del prompt (Nodo hoja)
        self.left: Optional['DecisionNode'] = None  # Rama 'Sí'
        self.right: Optional['DecisionNode'] = None # Rama 'No'

    def is_leaf(self) -> bool:
        """Retorna True si el nodo es hoja (contiene un sufijo)."""
        return self.suffix is not None


class Chatbot:
    """Clase que representa a un Chatbot individual (Módulo 3 y datos de hoja del N-ario)."""
    def __init__(self, bot_id: str, name: str, base_prompt: str, decision_tree_data: Optional[Dict] = None):
        self.id: str = bot_id
        self.name: str = name
        self.base_prompt: str = base_prompt
        # Carga el árbol de decisiones del chatbot, o asigna el predeterminado si es nuevo
        if decision_tree_data:
            self.decision_tree_root: DecisionNode = self.deserialize_decision_tree(decision_tree_data)
        else:
            self.decision_tree_root: DecisionNode = self.build_default_decision_tree()

    def build_default_decision_tree(self) -> DecisionNode:
        """Crea el árbol binario de decisión estándar para prompts dinámicos."""
        root = DecisionNode(question="¿El usuario requiere rigor académico o técnico profesional?")
        
        # Rama Sí (Izquierda) -> Ámbito formal/académico
        root.left = DecisionNode(question="¿El usuario es un docente, investigador o especialista senior?")
        root.left.left = DecisionNode(suffix="Responde con alto rigor académico, precisión técnica formal y anexa referencias bibliográficas verificables.")
        root.left.right = DecisionNode(suffix="Responde de forma didáctica pero académicamente estructurada, explicando conceptos paso a paso.")
        
        # Rama No (Derecha) -> Ámbito general/comercial
        root.right = DecisionNode(question="¿El chatbot se usará para atención al cliente y soporte de ventas?")
        root.right.left = DecisionNode(suffix="Responde con tono muy persuasivo, empático, entusiasta y centrado en la resolución de problemas.")
        root.right.right = DecisionNode(suffix="Responde de forma casual, moderna, amigable y muy concisa, adecuada para canales conversacionales rápidos.")
        
        return root

    def serialize_decision_tree(self) -> Dict:
        """Serializa de manera recursiva el árbol de decisiones a diccionario para JSON."""
        def serialize_helper(node: Optional[DecisionNode]) -> Optional[Dict]:
            if not node:
                return None
            if node.is_leaf():
                return {"suffix": node.suffix}
            return {
                "question": node.question,
                "left": serialize_helper(node.left),
                "right": serialize_helper(node.right)
            }
        return serialize_helper(self.decision_tree_root)

    def deserialize_decision_tree(self, data: Dict) -> DecisionNode:
        """Reconstruye el árbol de decisiones a partir de datos serializados."""
        if not data:
            return self.build_default_decision_tree()
        
        if "suffix" in data:
            return DecisionNode(suffix=data["suffix"])
            
        node = DecisionNode(question=data.get("question", ""))
        node.left = self.deserialize_decision_tree(data.get("left", {}))
        node.right = self.deserialize_decision_tree(data.get("right", {}))
        return node
