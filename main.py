"""
Universidad José Antonio Páez
Facultad de Ingeniería
Escuela de Ingeniería en Computación
Materia: Estructura de Datos
Parcial IV (15%) - Estructura de Árboles

GEMINI MESH - Sistema de Orquestación de Chatbots Dinámicos
Clase Principal: `main` (mantiene y coordina el bucle de la aplicación)

Este módulo importa todas las estructuras de datos y utilidades modularizadas:
- NaryNode (nary_tree.py)
- AVLTree, AVLNode (avl_tree.py)
- Chatbot, DecisionNode (chatbot.py)
- BTree, BTreeNode (btree.py)
- AuditLinkedList, LogNode (audit.py)
- Validaciones y estilos (utils.py)
"""

import os
import json
from typing import List, Dict, Optional, Tuple

# Importaciones modulares por cada clase a su nombre
from utils import (
    Style, clean_command_args, validate_path_syntax, 
    validate_id_syntax, validate_timestamp_format, get_current_timestamp
)
from audit import AuditLinkedList
from chatbot import Chatbot, DecisionNode
from nary_tree import NaryNode
from avl_tree import AVLTree
from btree import BTree


class main:
    """
    Clase principal que coordina el sistema GEMINI MESH.
    Mantiene el ciclo interactivo de lectura y procesamiento de comandos de consola,
    conecta los diferentes árboles de datos y gestiona la auditoría de fallos.
    """
    def __init__(self):
        # Inicializar estructuras de datos básicas
        self.root_node: NaryNode = NaryNode("Raiz", is_category=True)
        self.avl_index: AVLTree = AVLTree()
        self.b_tree_logs: BTree = BTree(t=2)  # Grado t=2 (Orden m=4)
        self.audit_list: AuditLinkedList = AuditLinkedList()

        # Nombres de archivos para persistencia local en JSON
        self.data_filename = "gemini_mesh_data.json"
        self.logs_filename = "audit_logs.json"

    # --------------------------------------------------------------------------
    # SERIALIZACIÓN Y PERSISTENCIA (MÓDULO 5)
    # --------------------------------------------------------------------------

    def save_data(self) -> bool:
        """Guarda la estructura del árbol jerárquico N-ario y bots en archivo JSON."""
        def serialize_node(node: NaryNode) -> Dict:
            node_dict = {
                "name": node.name,
                "is_category": node.is_category
            }
            if not node.is_category and node.chatbot:
                node_dict["chatbot"] = {
                    "id": node.chatbot.id,
                    "name": node.chatbot.name,
                    "base_prompt": node.chatbot.base_prompt,
                    "decision_tree": node.chatbot.serialize_decision_tree()
                }
            else:
                node_dict["children"] = [serialize_node(child) for child in node.children.values()]
            return node_dict

        try:
            tree_data = serialize_node(self.root_node)
            with open(self.data_filename, 'w', encoding='utf-8') as f:
                json.dump(tree_data, f, indent=4, ensure_ascii=False)
            
            # Guardar también el historial de logs de la Lista Enlazada
            logs_data = self.audit_list.to_list()
            with open(self.logs_filename, 'w', encoding='utf-8') as f:
                json.dump(logs_data, f, indent=4, ensure_ascii=False)
            
            return True
        except Exception as e:
            print(f"⚠️ Error al guardar datos: {e}")
            self.log_event("SAVE_ERROR", f"Fallo al guardar archivos JSON de persistencia: {e}")
            return False

    def load_data(self) -> bool:
        """Carga datos desde archivos JSON. Si no existen, carga los datos por defecto."""
        def deserialize_node(data: Dict, parent: Optional[NaryNode] = None) -> NaryNode:
            name = data.get("name", "")
            is_category = data.get("is_category", True)
            
            if not is_category:
                bot_data = data.get("chatbot", {})
                chatbot = Chatbot(
                    bot_id=bot_data.get("id", ""),
                    name=bot_data.get("name", ""),
                    base_prompt=bot_data.get("base_prompt", ""),
                    decision_tree_data=bot_data.get("decision_tree")
                )
                node = NaryNode(name, is_category=False, chatbot=chatbot, parent=parent)
                return node
            else:
                node = NaryNode(name, is_category=True, parent=parent)
                for child_data in data.get("children", []):
                    child_node = deserialize_node(child_data, parent=node)
                    node.children[child_node.name] = child_node
                return node

        # 1. Cargar Estructuras y Bots
        if os.path.exists(self.data_filename):
            try:
                with open(self.data_filename, 'r', encoding='utf-8') as f:
                    tree_data = json.load(f)
                self.root_node = deserialize_node(tree_data)
                
                # Reconstruir índice de búsqueda AVL en base al árbol jerárquico N-ario
                self.avl_index.clear()
                self._populate_avl_from_nary(self.root_node)
            except Exception as e:
                print(f"⚠️ Fallo al cargar {self.data_filename}. Cargando datos por defecto. Error: {e}")
                self.load_default_data()
        else:
            self.load_default_data()

        # 2. Cargar Logs de Auditoría
        if os.path.exists(self.logs_filename):
            try:
                with open(self.logs_filename, 'r', encoding='utf-8') as f:
                    logs_data = json.load(f)
                
                self.audit_list.clear()
                self.b_tree_logs.clear()
                
                for log_item in logs_data:
                    ts = log_item.get("timestamp", "")
                    code = log_item.get("error_code", "")
                    desc = log_item.get("description", "")
                    if ts and code:
                        self.audit_list.append(ts, code, desc)
                        self.b_tree_logs.insert(ts, log_item)
            except Exception as e:
                print(f"⚠️ Fallo al cargar {self.logs_filename}. Error: {e}")
        else:
            self._load_default_logs()
            
        return True

    def _populate_avl_from_nary(self, node: NaryNode):
        """Recorrido recursivo para indexar todos los chatbots en el árbol AVL."""
        if not node.is_category:
            if node.chatbot:
                self.avl_index.insert(node.chatbot.id, node.chatbot)
        else:
            for child in node.children.values():
                self._populate_avl_from_nary(child)

    def load_default_data(self):
        """Inicializa el sistema con datos de prueba predeterminados de la Universidad."""
        print(f"{Style.YELLOW}ℹ️ Inicializando sistema con datos académicos y comerciales por defecto...{Style.RESET}")
        
        # Limpiar
        self.root_node = NaryNode("Raiz", is_category=True)
        self.avl_index.clear()

        # Categoría Raíz -> Académico
        acad = self.root_node.add_child("Academico", is_category=True)
        # Categoría Raíz -> Académico -> Matemáticas
        math = acad.add_child("Matematicas", is_category=True)
        
        # Chatbot Cálculo en Matemáticas
        bot_calculo_obj = Chatbot("bot_calculo", "Bot de Cálculo", "Eres un asistente virtual avanzado especialista en cálculo diferencial, integral y álgebra lineal.")
        math.add_child("Bot_Calculo", is_category=False, chatbot=bot_calculo_obj)
        self.avl_index.insert("bot_calculo", bot_calculo_obj)

        # Categoría Raíz -> Académico -> Historia
        hist = acad.add_child("Historia", is_category=True)
        bot_historia_obj = Chatbot("bot_historia", "Bot de Historia", "Eres un chatbot de Inteligencia Actor que explica la historia universal en base a hechos documentados.")
        hist.add_child("Bot_Historia", is_category=False, chatbot=bot_historia_obj)
        self.avl_index.insert("bot_historia", bot_historia_obj)

        # Categoría Raíz -> Ventas
        ventas = self.root_node.add_child("Ventas", is_category=True)
        # Categoría Raíz -> Ventas -> Soporte
        soporte = ventas.add_child("Soporte", is_category=True)
        bot_soporte_obj = Chatbot("bot_soporte", "Bot de Soporte Técnico", "Eres el chatbot oficial del soporte técnico GEMINI MESH encargado de resolver incidentes.")
        soporte.add_child("Bot_Soporte", is_category=False, chatbot=bot_soporte_obj)
        self.avl_index.insert("bot_soporte", bot_soporte_obj)

        # Categoría Raíz -> Ventas -> Promocion
        promo = ventas.add_child("Promocion", is_category=True)
        bot_promo_obj = Chatbot("bot_promo", "Bot Promocional", "Eres un asistente comercial enfocado en guiar a los clientes en la compra de licencias GEMINI MESH.")
        promo.add_child("Bot_Promo", is_category=False, chatbot=bot_promo_obj)
        self.avl_index.insert("bot_promo", bot_promo_obj)

    def _load_default_logs(self):
        """Registra logs iniciales de prueba para validar el motor de búsqueda del B-Tree."""
        self.audit_list.clear()
        self.b_tree_logs.clear()
        
        default_logs = [
            ("2026-05-20T08:00:00", "API_AUTH_FAIL", "Fallo crítico en el handshake SSL con la API principal de OpenAI."),
            ("2026-05-20T09:15:30", "QUEUE_OVERFLOW", "Desbordamiento de buffer en la cola interna de mensajes en bot_calculo."),
            ("2026-05-20T10:45:10", "ID_NOT_FOUND", "Error de indexación rápida: ID 'bot_inexistente' consultado pero no encontrado en el AVL."),
            ("2026-05-20T11:20:45", "DB_DISCONNECT", "Pérdida temporal de conexión con el almacenamiento local persistente JSON.")
        ]
        
        for ts, code, desc in default_logs:
            self.audit_list.append(ts, code, desc)
            self.b_tree_logs.insert(ts, {"timestamp": ts, "error_code": code, "description": desc})

    # --------------------------------------------------------------------------
    # MOTOR DE LOGS Y AUDITORÍA
    # --------------------------------------------------------------------------

    def log_event(self, error_code: str, description: str):
        """Registra un evento de error de manera simultánea en la Lista Enlazada y el B-Tree."""
        ts = get_current_timestamp()
        log_data = {
            "timestamp": ts,
            "error_code": error_code,
            "description": description
        }
        # Registrar en Lista Enlazada cronológica
        self.audit_list.append(ts, error_code, description)
        # Indexar en B-Tree para consultas de alta velocidad por rango de fechas
        self.b_tree_logs.insert(ts, log_data)
        # Guardar cambios en caliente
        self.save_data()

    # --------------------------------------------------------------------------
    # INTERFAZ Y MANEJO DE COMANDOS
    # --------------------------------------------------------------------------

    def run(self):
        """Bucle interactivo principal de consola."""
        # Cargar datos al iniciar el programa
        self.load_data()
        
        print("\n" + "=" * 80)
        print(f" {Style.BOLD}{Style.CYAN}UNIVERSIDAD JOSÉ ANTONIO PÁEZ - ESCUELA DE INGENIERÍA EN COMPUTACIÓN{Style.RESET}")
        print(f" {Style.BOLD}{Style.GREEN}GEMINI MESH - SISTEMA DE ORQUESTACIÓN DE CHATBOTS DINÁMICOS (PARCIAL IV){Style.RESET}")
        print(f" {Style.CYAN}Desarrollado bajo el paradigma OOP utilizando Árboles (N-arios, AVL, Binarios, B-Tree){Style.RESET}")
        print("=" * 80)
        print(" Escriba 'help' para ver una guía completa de los comandos disponibles.")
        print("=" * 80)

        while True:
            try:
                line = input(f"\n{Style.CYAN}gemini-mesh:{Style.YELLOW}~$ {Style.RESET}").strip()
                if not line:
                    continue

                args = clean_command_args(line)
                cmd = args[0].lower()

                if cmd == "exit":
                    print(f"\n{Style.GREEN}Guardando datos y saliendo del sistema GEMINI MESH... ¡Éxito en su defensa presencial!{Style.RESET}\n")
                    self.save_data()
                    break

                elif cmd == "help":
                    self.cmd_help()

                elif cmd == "mkdir":
                    self.cmd_mkdir(args)

                elif cmd == "tree":
                    self.cmd_tree()

                elif cmd == "find":
                    self.cmd_find(args)

                elif cmd == "log-range":
                    self.cmd_log_range(args)

                elif cmd == "create-bot":
                    self.cmd_create_bot(args)

                elif cmd == "move-bot":
                    self.cmd_move_bot(args)

                elif cmd == "delete-bot":
                    self.cmd_delete_bot(args)

                elif cmd == "run-prompt":
                    self.cmd_run_prompt(args)

                elif cmd == "trigger-error":
                    self.cmd_trigger_error(args)

                elif cmd == "list-logs":
                    self.cmd_list_logs()

                elif cmd == "save":
                    if self.save_data():
                        print(f"🎉 {Style.GREEN}Estructuras y bitácora guardadas exitosamente en JSON.{Style.RESET}")

                else:
                    print(f"⚠️ {Style.RED}Comando no reconocido: '{args[0]}'. Escriba 'help' para comandos válidos.{Style.RESET}")

            except KeyboardInterrupt:
                print(f"\n\n{Style.YELLOW}Bucle interrumpido. Guardando datos y cerrando GEMINI MESH...{Style.RESET}")
                self.save_data()
                break
            except Exception as e:
                print(f"💥 {Style.RED}Ocurrió un error inesperado al procesar el comando: {e}{Style.RESET}")
                self.log_event("CMD_EXECUTION_FAIL", f"Excepción crítica procesando entrada: {e}")

    # --------------------------------------------------------------------------
    # COMANDOS DE CONSOLA - DETALLE
    # --------------------------------------------------------------------------

    def cmd_help(self):
        """Muestra la tabla de comandos y manual de uso en consola."""
        print(f"\n{Style.BOLD}{Style.CYAN}GUÍA DE COMANDOS DISPONIBLES EN GEMINI MESH:{Style.RESET}")
        print("-" * 90)
        print(f"{Style.BOLD}Comando           Sintaxis                                  Descripción{Style.RESET}")
        print("-" * 90)
        print(f"mkdir             mkdir <ruta>                              Crea una categoría en el Árbol N-ario (ej: mkdir /Raiz/Ventas).")
        print(f"tree              tree                                      Muestra en consola el árbol jerárquico N-ario (estilo Linux).")
        print(f"find              find <id>                                 Busca un bot en el AVL, mostrando los nodos de búsqueda visitados.")
        print(f"log-range         log-range <fecha1> <fecha2>               Busca logs en B-Tree entre 2 marcas de tiempo ISO (rango de fechas).")
        print("-" * 90)
        print(f"create-bot        create-bot <id> <nombre> <ruta> <prompt>  Instancia un Chatbot, agregándolo a N-ario y balanceándolo en AVL.")
        print(f"move-bot          move-bot <id> <nueva_ruta_cat>            Mueve un bot de categoría dentro del directorio Árbol N-ario.")
        print(f"delete-bot        delete-bot <id>                           Remueve un bot por completo del Árbol N-ario y del Árbol AVL.")
        print(f"run-prompt        run-prompt <id>                           Evalúa el Árbol Binario de prompts para el bot especificado.")
        print(f"trigger-error     trigger-error <código> <descripción>      Fuerza el registro de un evento de error simulado en los logs.")
        print(f"list-logs         list-logs                                 Muestra la Lista Enlazada cronológica completa de auditoría.")
        print(f"save              save                                      Serializa el estado del sistema en archivos JSON manualmente.")
        print(f"exit              exit                                      Guarda los cambios persistentes y finaliza el programa.")
        print("-" * 90)
        print(f"Formato de Marca de Tiempo (Log-Range): YYYY-MM-DDTHH:MM:SS (Ej: 2026-05-20T08:00:00)")

    def cmd_mkdir(self, args: List[str]):
        """Comando mkdir: Crea un nuevo nodo categoría en el Árbol N-ario."""
        if len(args) < 2:
            print(f"⚠️ {Style.RED}Sintaxis incorrecta. Uso: mkdir <ruta_absoluta>{Style.RESET}")
            print(f"Ejemplo: mkdir /Raiz/Academico/Fisica")
            return

        path = args[1]
        
        # Validar sintaxis de la ruta
        if not validate_path_syntax(path):
            print(f"⚠️ {Style.RED}Error de Validación: Ruta inválida. Debe comenzar con '/Raiz' y poseer caracteres alfanuméricos.{Style.RESET}")
            self.log_event("INVALID_PATH_SYNTAX", f"Intento fallido de mkdir con sintaxis inválida: '{path}'")
            return

        parts = [p for p in path.split("/") if p]
        curr = self.root_node

        # Recorrer/Crear jerarquía recursivamente
        created_any = False
        for part in parts[1:]:  # Omitimos parts[0] que es "Raiz"
            if part in curr.children:
                child = curr.children[part]
                if not child.is_category:
                    print(f"⚠️ {Style.RED}Error: '{part}' existe en la ruta pero es un Chatbot, no una categoría.{Style.RESET}")
                    self.log_event("MKDIR_CONFLICT", f"Conflicto en mkdir: '{part}' es un chatbot en la ruta '{path}'")
                    return
                curr = child
            else:
                try:
                    curr = curr.add_child(part, is_category=True)
                    created_any = True
                except Exception as e:
                    print(f"⚠️ {Style.RED}Error al crear categoría: {e}{Style.RESET}")
                    return

        if created_any:
            print(f"📁 {Style.GREEN}Categoría jerárquica '{path}' creada exitosamente en el Árbol N-ario.{Style.RESET}")
            self.save_data()
        else:
            print(f"ℹ️ La categoría '{path}' ya existe en el árbol. No se realizaron cambios.")

    def cmd_tree(self):
        """Comando tree: Recorre el Árbol N-ario en profundidad y lo imprime con indentación visual."""
        print(f"\n{Style.BOLD}{Style.CYAN}DIRECTORIO JERÁRQUICO DE PERFILES (ÁRBOL N-ARIO):{Style.RESET}")
        print("-" * 60)
        
        def render_tree_recursive(node: NaryNode, prefix: str = "", is_last: bool = True):
            connector = "└── " if is_last else "├── "
            
            # Nombre a mostrar con formato
            if node.parent is None:
                # Nodo Raíz
                print(f"📁 {Style.BOLD}{Style.BLUE}{node.name}{Style.RESET}")
            else:
                if node.is_category:
                    print(f"{prefix}{connector}📁 {Style.BOLD}{Style.CYAN}{node.name}{Style.RESET}")
                else:
                    bot = node.chatbot
                    info = f"🤖 {Style.GREEN}{node.name}{Style.RESET} [ID: {Style.YELLOW}{bot.id}{Style.RESET}]"
                    print(f"{prefix}{connector}{info}")
            
            # Preparar prefijo para hijos
            new_prefix = prefix + ("    " if is_last else "│   ")
            
            # Obtener y clasificar hijos (ordenar alfabéticamente para orden predecible)
            hijos = sorted(list(node.children.values()), key=lambda x: (not x.is_category, x.name.lower()))
            hijos_count = len(hijos)
            
            for index, hijo in enumerate(hijos):
                render_tree_recursive(hijo, new_prefix, index == hijos_count - 1)

        render_tree_recursive(self.root_node)
        print("-" * 60)

    def cmd_find(self, args: List[str]):
        """
        Comando find <id>: Busca un bot consultando directamente el Árbol AVL.
        Muestra la ruta de nodos visitados en el balanceo y la información del bot.
        """
        if len(args) < 2:
            print(f"⚠️ {Style.RED}Sintaxis incorrecta. Uso: find <id_chatbot>{Style.RESET}")
            return

        bot_id = args[1]
        
        if not validate_id_syntax(bot_id):
            print(f"⚠️ {Style.RED}Error de Validación: El ID '{bot_id}' tiene formato inválido.{Style.RESET}")
            return

        # Consultar directamente el Árbol AVL
        chatbot, visited_nodes = self.avl_index.find(bot_id)

        print(f"\n🔎 {Style.BOLD}Buscando chatbot '{bot_id}' en el Índice AVL...{Style.RESET}")
        print(f"Camino de búsqueda (nodos AVL visitados): {Style.CYAN}{' ➔ '.join(visited_nodes) if visited_nodes else 'Ninguno (Árbol Vacío)'}{Style.RESET}")

        if chatbot:
            # Buscar el bot en el árbol N-ario para obtener su ubicación/ruta física
            nary_node = self._find_in_nary_by_bot(self.root_node, chatbot)
            categoria = nary_node.parent.get_path() if nary_node and nary_node.parent else "Desconocido"
            
            print(f"\n✅ {Style.GREEN}¡Chatbot Encontrado!{Style.RESET}")
            print(f"ID Único:     {Style.YELLOW}{chatbot.id}{Style.RESET}")
            print(f"Nombre:       {chatbot.name}")
            print(f"Ruta N-aria:  {Style.CYAN}{categoria}/{nary_node.name if nary_node else ''}{Style.RESET}")
            print(f"Prompt Base:  \"{chatbot.base_prompt}\"")
        else:
            print(f"\n❌ {Style.RED}Error: El chatbot con ID '{bot_id}' no se encuentra en el sistema.{Style.RESET}")
            # Registrar fallo de ID No Encontrado en auditoría
            self.log_event("ID_NOT_FOUND", f"Búsqueda AVL fallida: El ID del chatbot '{bot_id}' no existe.")

    def _find_in_nary_by_bot(self, node: NaryNode, chatbot: Chatbot) -> Optional[NaryNode]:
        """Busca recursivamente el nodo del Árbol N-ario que contiene la referencia del chatbot."""
        if not node.is_category:
            if node.chatbot == chatbot:
                return node
            return None
        for child in node.children.values():
            found = self._find_in_nary_by_bot(child, chatbot)
            if found:
                return found
        return None

    def cmd_log_range(self, args: List[str]):
        """
        Comando log-range <fecha1> <fecha2>: Consulta el B-Tree de marcas de tiempo
        para extraer e imprimir los logs generados entre ambas fechas.
        """
        if len(args) < 3:
            print(f"⚠️ {Style.RED}Sintaxis incorrecta. Uso: log-range <fecha_inicio> <fecha_fin>{Style.RESET}")
            print(f"Ejemplo: log-range 2026-05-20T08:00:00 2026-05-20T12:00:00")
            return

        f1 = args[1]
        f2 = args[2]

        # Validaciones de formato de fecha ISO 8601
        if not validate_timestamp_format(f1):
            print(f"⚠️ {Style.RED}Error: La fecha de inicio '{f1}' no cumple con el formato YYYY-MM-DDTHH:MM:SS{Style.RESET}")
            return
        if not validate_timestamp_format(f2):
            print(f"⚠️ {Style.RED}Error: La fecha de fin '{f2}' no cumple con el formato YYYY-MM-DDTHH:MM:SS{Style.RESET}")
            return
        if f1 > f2:
            print(f"⚠️ {Style.RED}Error: La fecha de inicio no puede ser posterior a la fecha de fin.{Style.RESET}")
            return

        print(f"\n📂 {Style.BOLD}Consultando B-Tree de Logs (Rango: {f1} a {f2})...{Style.RESET}")
        
        # Ejecutar búsqueda por rango en el B-Tree
        logs_found = self.b_tree_logs.search_range(f1, f2)

        if logs_found:
            print(f"\nSe encontraron {Style.GREEN}{len(logs_found)}{Style.RESET} eventos de auditoría en ese rango:")
            print("-" * 110)
            print(f"{Style.BOLD}{'Fecha/Hora':<22} | {'Código Error':<20} | {'Descripción':<60}{Style.RESET}")
            print("-" * 110)
            for log in logs_found:
                print(f"{log['timestamp']:<22} | {Style.RED}{log['error_code']:<20}{Style.RESET} | {log['description']:<60}")
            print("-" * 110)
        else:
            print(f"\nℹ️ {Style.YELLOW}No se registraron fallos ni eventos en el rango de tiempo seleccionado.{Style.RESET}")

    def cmd_create_bot(self, args: List[str]):
        """
        Comando create-bot <id> <nombre> <ruta_categoria> <prompt_base>
        Instancia un bot en el Árbol N-ario y lo indexa de forma balanceada en el AVL.
        """
        if len(args) < 5:
            print(f"⚠️ {Style.RED}Sintaxis incorrecta. Uso: create-bot <id> <nombre> <ruta_categoria> <prompt_base>{Style.RESET}")
            print(f"Ejemplo: create-bot bot_calculo2 \"Bot Cálculo II\" /Raiz/Academico/Matematicas \"Especialista en integrales múltiples\"")
            return

        bot_id = args[1]
        name = args[2]
        category_path = args[3]
        base_prompt = args[4]

        # Validaciones de datos
        if not validate_id_syntax(bot_id):
            print(f"⚠️ {Style.RED}Error de Validación: El ID '{bot_id}' solo puede tener caracteres alfanuméricos y guiones bajos.{Style.RESET}")
            return

        if not validate_path_syntax(category_path):
            print(f"⚠️ {Style.RED}Error de Validación: La ruta '{category_path}' posee formato sintáctico inválido.{Style.RESET}")
            return

        # 1. Comprobar si el ID ya existe en el sistema mediante el AVL en tiempo O(log N)
        existing, _ = self.avl_index.find(bot_id)
        if existing:
            print(f"⚠️ {Style.RED}Error: Ya existe un chatbot registrado con el ID '{bot_id}' (Duplicado).{Style.RESET}")
            self.log_event("DUPLICATE_BOT_ID", f"Intento fallido de creación de chatbot. ID duplicado: '{bot_id}'")
            return

        # 2. Localizar la categoría en el Árbol N-ario
        parts = [p for p in category_path.split("/") if p]
        curr = self.root_node
        
        # Navegar
        for part in parts[1:]:
            if part in curr.children:
                curr = curr.children[part]
                if not curr.is_category:
                    print(f"⚠️ {Style.RED}Error: La categoría intermedia '{part}' es un bot en la ruta física.{Style.RESET}")
                    return
            else:
                curr = curr.add_child(part, is_category=True)

        # 3. Comprobar que en el nodo de destino no haya un nombre de bot idéntico
        node_name = name.replace(" ", "_")
        if node_name in curr.children:
            print(f"⚠️ {Style.RED}Error: Ya existe una categoría o chatbot llamado '{node_name}' en '{category_path}'.{Style.RESET}")
            return

        # 4. Crear el Chatbot e insertarlo
        try:
            new_bot = Chatbot(bot_id=bot_id, name=name, base_prompt=base_prompt)
            # Agregar nodo hoja al Árbol N-ario
            curr.add_child(node_name, is_category=False, chatbot=new_bot)
            # Insertar referencia en el Árbol AVL para indexación instantánea
            self.avl_index.insert(bot_id, new_bot)
            
            print(f"🤖 {Style.GREEN}¡Chatbot '{name}' (ID: {bot_id}) creado e indexado con éxito!{Style.RESET}")
            self.save_data()
        except Exception as e:
            print(f"⚠️ {Style.RED}Fallo durante la creación física del chatbot: {e}{Style.RESET}")
            self.log_event("CREATE_BOT_FAIL", f"Fallo al insertar chatbot '{bot_id}' en estructuras: {e}")

    def cmd_move_bot(self, args: List[str]):
        """
        Comando move-bot <id> <nueva_ruta_categoria>
        Mueve un bot de una categoría a otra en el Árbol N-ario.
        """
        if len(args) < 3:
            print(f"⚠️ {Style.RED}Sintaxis incorrecta. Uso: move-bot <id_chatbot> <nueva_ruta_categoria>{Style.RESET}")
            return

        bot_id = args[1]
        dest_path = args[2]

        if not validate_path_syntax(dest_path):
            print(f"⚠️ {Style.RED}Error de Validación: La ruta destino '{dest_path}' posee formato sintáctico inválido.{Style.RESET}")
            return

        # 1. Comprobar si el chatbot existe mediante el AVL
        chatbot, _ = self.avl_index.find(bot_id)
        if not chatbot:
            print(f"⚠️ {Style.RED}Error: El chatbot con ID '{bot_id}' no existe en el sistema.{Style.RESET}")
            return

        # 2. Localizar el nodo físico actual en el Árbol N-ario
        current_node = self._find_in_nary_by_bot(self.root_node, chatbot)
        if not current_node:
            print(f"⚠️ {Style.RED}Error estructural: No se halló el nodo físico del bot '{bot_id}' en el Árbol N-ario.{Style.RESET}")
            return

        # 3. Localizar la categoría destino
        dest_parts = [p for p in dest_path.split("/") if p]
        dest_cat = self.root_node
        for part in dest_parts[1:]:
            if part in dest_cat.children:
                dest_cat = dest_cat.children[part]
                if not dest_cat.is_category:
                    print(f"⚠️ {Style.RED}Error: El destino '{part}' en la ruta física es un chatbot.{Style.RESET}")
                    return
            else:
                # Crear la categoría intermedia si no existe
                dest_cat = dest_cat.add_child(part, is_category=True)

        # 4. Validar colisión de nombres en la categoría destino
        bot_node_name = current_node.name
        if bot_node_name in dest_cat.children:
            print(f"⚠️ {Style.RED}Error: Ya existe un bot o categoría llamado '{bot_node_name}' en el destino '{dest_path}'.{Style.RESET}")
            return

        # 5. Ejecutar el traslado
        # Desvincular de su padre actual
        old_parent = current_node.parent
        if old_parent:
            old_parent.remove_child(bot_node_name)
        
        # Vincular al nuevo padre
        current_node.parent = dest_cat
        dest_cat.children[bot_node_name] = current_node

        print(f"🚀 {Style.GREEN}El Chatbot '{chatbot.name}' (ID: {bot_id}) se trasladó exitosamente a '{dest_path}'.{Style.RESET}")
        self.save_data()

    def cmd_delete_bot(self, args: List[str]):
        """
        Comando delete-bot <id>
        Elimina un bot de ambas estructuras (Árbol N-ario y AVL) de forma balanceada.
        """
        if len(args) < 2:
            print(f"⚠️ {Style.RED}Sintaxis incorrecta. Uso: delete-bot <id_chatbot>{Style.RESET}")
            return

        bot_id = args[1]

        # 1. Comprobar si existe en AVL
        chatbot, _ = self.avl_index.find(bot_id)
        if not chatbot:
            print(f"⚠️ {Style.RED}Error: No se puede eliminar. El chatbot con ID '{bot_id}' no existe.{Style.RESET}")
            return

        # 2. Localizar y eliminar del Árbol N-ario
        nary_node = self._find_in_nary_by_bot(self.root_node, chatbot)
        if nary_node and nary_node.parent:
            parent_node = nary_node.parent
            parent_node.remove_child(nary_node.name)
            print(f"🗑️ Eliminado del Árbol N-ario (Ubicación física).")
        else:
            print(f"⚠️ Alerta: El chatbot no se halló en el Árbol N-ario, eliminando índice AVL.")

        # 3. Eliminar del Árbol AVL rebalanceándolo
        try:
            self.avl_index.delete(bot_id)
            print(f"📉 {Style.GREEN}Chatbot '{bot_id}' removido y Árbol AVL rebalanceado exitosamente.{Style.RESET}")
            self.save_data()
        except Exception as e:
            print(f"⚠️ {Style.RED}Error al eliminar del AVL: {e}{Style.RESET}")
            self.log_event("DELETE_AVL_FAIL", f"Fallo al eliminar ID '{bot_id}' de AVL: {e}")

    def cmd_run_prompt(self, args: List[str]):
        """
        Comando run-prompt <id>: Evalúa interactivamente el árbol binario de decisiones
        para generar un prompt dinámico para un chatbot.
        """
        if len(args) < 2:
            print(f"⚠️ {Style.RED}Sintaxis incorrecta. Uso: run-prompt <id_chatbot>{Style.RESET}")
            return

        bot_id = args[1]

        # Buscar bot en AVL
        chatbot, _ = self.avl_index.find(bot_id)
        if not chatbot:
            print(f"⚠️ {Style.RED}Error: El chatbot con ID '{bot_id}' no existe en el sistema.{Style.RESET}")
            self.log_event("RUN_PROMPT_FAIL", f"Evaluación de prompt fallida: ID '{bot_id}' no encontrado.")
            return

        print(f"\n" + "=" * 60)
        print(f"🤖 {Style.BOLD}MOTOR DE DECISIONES DE PROMPT - CHATBOT: {chatbot.name} (ID: {chatbot.id}){Style.RESET}")
        print(f"=" * 60)
        print(f"Prompt base configurado: {Style.CYAN}\"{chatbot.base_prompt}\"{Style.RESET}")
        print("\nResponda las siguientes preguntas de contexto para armar la instrucción:")

        # Recorrer árbol binario de decisiones
        curr_node = chatbot.decision_tree_root
        while curr_node and not curr_node.is_leaf():
            print(f"\n❓ {Style.BOLD}{curr_node.question}{Style.RESET}")
            while True:
                resp = input(f"   Responda ({Style.GREEN}si{Style.RESET}/{Style.RED}no{Style.RESET}): ").strip().lower()
                if resp in ["si", "sí", "s"]:
                    curr_node = curr_node.left
                    break
                elif resp in ["no", "n"]:
                    curr_node = curr_node.right
                    break
                else:
                    print(f"   ⚠️ {Style.YELLOW}Entrada inválida. Por favor responda 'si' o 'no'.{Style.RESET}")

        suffix = curr_node.suffix if curr_node else "Sin directivas adicionales."
        print(f"\n{Style.GREEN}✔ Árbol de decisiones completado.{Style.RESET}")
        print(f"Sufijo de prompt seleccionado: {Style.MAGENTA}\"{suffix}\"{Style.RESET}")

        # Solicitar prompt
        print("-" * 60)
        query = input(f"\n📝 {Style.BOLD}Ingrese la consulta para el chatbot:{Style.RESET}\n   > ").strip()
        while not query:
            query = input(f"   ⚠️ La consulta no puede estar vacía. Ingrese mensaje:\n   > ").strip()

        # Generar Prompt Final Orquestado
        full_system_prompt = f"{chatbot.base_prompt} {suffix}"
        
        print("\n" + "=" * 80)
        print(f"🚀 {Style.BOLD}{Style.GREEN}PROMPT ORQUESTADO ENVIADO A GEMINI MESH:{Style.RESET}")
        print("-" * 80)
        print(f"{Style.CYAN}System Instructions:{Style.RESET} {full_system_prompt}")
        print(f"{Style.CYAN}User Prompt:        {Style.RESET} {query}")
        print("=" * 80)

    def cmd_trigger_error(self, args: List[str]):
        """Comando trigger-error <code> <desc>: Inserta un log de fallo para testear la auditoría."""
        if len(args) < 3:
            print(f"⚠️ {Style.RED}Sintaxis incorrecta. Uso: trigger-error <código_error> <descripción>{Style.RESET}")
            return

        code = args[1]
        desc = args[2]

        self.log_event(code, desc)
        print(f"🚨 {Style.GREEN}Evento de auditoría registrado e indexado en el B-Tree exitosamente.{Style.RESET}")

    def cmd_list_logs(self):
        """Muestra los logs de la Lista Enlazada cronológica (Módulo 5)."""
        print(f"\n{Style.BOLD}{Style.CYAN}BITÁCORA CRONOLÓGICA DE AUDITORÍA (LISTA ENLAZADA DE EVENTOS):{Style.RESET}")
        print("-" * 110)
        print(f"{Style.BOLD}{'Fecha/Hora':<22} | {'Código Error':<20} | {'Descripción':<60}{Style.RESET}")
        print("-" * 110)
        
        curr = self.audit_list.head
        if not curr:
            print(f"            {Style.YELLOW}No hay registros de auditoría en la Lista Enlazada actual.{Style.RESET}")
        
        while curr:
            print(f"{curr.timestamp:<22} | {Style.RED}{curr.error_code:<20}{Style.RESET} | {curr.description:<60}")
            curr = curr.next
            
        print("-" * 110)
        print(f"Total eventos en memoria (Lista Enlazada): {Style.GREEN}{self.audit_list.size}{Style.RESET}")


# ==============================================================================
# PUNTO DE ENTRADA A LA APLICACIÓN
# ==============================================================================
if __name__ == "__main__":
    app = main()
    app.run()
