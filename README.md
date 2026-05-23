# GEMINI MESH - Sistema de Orquestación de Chatbots Dinámicos

## Universidad José Antonio Páez
* **Facultad**: Ingeniería
* **Escuela**: Ingeniería en Computación
* **Materia**: Algoritmo y estructura II
* **Proyecto**: Parcial VI (15%) - Estructura de Árboles

---

## 📌 Descripción del Proyecto

**GEMINI MESH** es un software avanzado de orquestación de chatbots de Inteligencia Artificial que gestiona miles de perfiles estructurados jerárquicamente, asegurando consultas de alta velocidad y registros de auditoría persistentes. 

El proyecto se diseñó bajo el paradigma de **Programación Orientada a Objetos (OOP)** y las buenas prácticas de modularización en ingeniería de software: **un archivo independiente por clase/módulo de estructura**. Todas las estructuras de datos han sido implementadas **desde cero** en Python, sin el uso de librerías externas de árboles o listas enlazadas.

---

## 📁 Arquitectura del Proyecto (Módulos y Clases)

El código está organizado en los siguientes archivos independientes dentro del espacio de trabajo:

1. **`chatbot.py`**:
   * Clase `Chatbot`: Representa a un perfil de bot (ID, nombre, prompt base y árbol de decisiones).
   * Clase `DecisionNode`: Implementación de un **Árbol Binario de Decisión** (Módulo 3) para armar sufijos de prompts interactivos (ej. Sí/No sobre contexto).
2. **`nary_tree.py`**:
   * Clase `NaryNode`: Implementa un **Árbol N-ario** (Módulo 1) para el directorio jerárquico. Los nodos internos representan las categorías de conocimiento y las hojas son las instancias de chatbots.
3. **`avl_tree.py`**:
   * Clase `AVLNode` y `AVLTree`: Implementa un **Árbol AVL balanceado** por ID de chatbot (Módulo 2). Sirve de índice de alta velocidad $O(\log N)$ para referenciar bots sin importar su categoría.
4. **`btree.py`**:
   * Clase `BTreeNode` y `BTree`: Implementa un **Árbol B (B-Tree)** de orden 4 / grado mínimo $t=2$ (Módulo 4) para indexar marcas de tiempo cronológicas.
5. **`audit.py`**:
   * Clase `LogNode` y `AuditLinkedList`: Implementa una **Lista Enlazada clásica** (Módulo 5) para almacenar cronológicamente la bitácora de eventos y fallos.
6. **`utils.py`**:
   * Contiene la paleta de colores para consola (`Style`), el parser de comandos de entrada (`clean_command_args`), y funciones auxiliares para validar sintaxis de rutas, IDs y marcas de tiempo.
7. **`main.py`**:
   * Clase `main`: El orquestador principal. Importa todos los módulos individuales, administra el ciclo de lectura de comandos de consola, las validaciones y maneja la persistencia de datos y logs en archivos `.json`.

---

## 🛠️ Guía de Consola y Comandos

Al iniciar el programa con `python main.py`, entrarás en el prompt interactivo de comandos `gemini-mesh:~$`. 

### Comandos Principales Requeridos

| Comando | Sintaxis sugerida | Descripción Técnica |
| :--- | :--- | :--- |
| **Categorizar** | `mkdir <ruta>` | Crea un nuevo nodo categoría en el Árbol N-ario (ej: `mkdir /Raiz/Ventas`). |
| **Ver Árbol** | `tree` | Recorre recursivamente en profundidad el Árbol N-ario e imprime su indentación visual (estilo comando `tree` de Linux). |
| **Búsqueda Rápida** | `find <id>` | Busca un chatbot consultando directamente el Árbol AVL. Imprime la información del bot y dibuja el camino de nodos visitados en el recorrido. |
| **Auditoría** | `log-range <fecha1> <fecha2>` | Realiza una búsqueda por rango en el B-Tree para recuperar e imprimir todos los logs de auditoría comprendidos entre dos marcas de tiempo (ISO 8601). |

### Comandos de Administración de Bots y Logs

* **`create-bot <id> <nombre> <ruta> <prompt>`**:
  * Crea un chatbot, agregándolo físicamente como hoja en el Árbol N-ario y vinculándolo como puntero balanceado en el AVL.
  * *Ejemplo*: `create-bot bot_calculo "Bot Calculo" /Raiz/Academico/Matematicas "Experto en derivadas"`
* **`move-bot <id> <nueva_ruta>`**:
  * Traslada un chatbot de una categoría a otra en el Árbol N-ario sin alterar el AVL, actualizando sus referencias.
  * *Ejemplo*: `move-bot bot_calculo /Raiz/Academico/Fisica`
* **`delete-bot <id>`**:
  * Remueve el chatbot por completo del Árbol N-ario y del Árbol AVL (efectuando rotaciones de rebalanceo automáticas en el AVL).
  * *Ejemplo*: `delete-bot bot_calculo`
* **`run-prompt <id>`**:
  * Evalúa de forma guiada el Árbol Binario de Decisión del bot seleccionado. Realiza preguntas de contexto (Sí/No) para armar una instrucción orquestada final con el prompt base y la consulta del usuario.
* **`trigger-error <código> <descripción>`**:
  * Registra y simula de forma inmediata la ocurrencia de un error en los logs de auditoría (Lista Enlazada cronológica y B-Tree indexado).
  * *Ejemplo*: `trigger-error DB_DISCONNECT "Desconexión inesperada de base de datos"`
* **`list-logs`**:
  * Imprime la Lista Enlazada cronológica completa de los logs de auditoría en memoria principal.
* **`save`**:
  * Guarda de forma manual el estado actual de las categorías, chatbots y logs en archivos JSON locales.
* **`exit`**:
  * Guarda de manera automática las modificaciones persistentes y sale del sistema GEMINI MESH.

---

## 💾 Persistencia en Archivos JSON

El sistema implementa persistencia estructural a través de dos archivos en el directorio raíz:
1. **`gemini_mesh_data.json`**: Guarda la serialización recursiva del Árbol N-ario y los Árboles Binarios de prompts de cada bot.
2. **`audit_logs.json`**: Guarda la bitácora de eventos del módulo de auditoría.

 Al iniciar la aplicación, si el sistema no encuentra archivos JSON previos, automáticamente cargará **datos de prueba por defecto** (bots académicos, de soporte, ventas y logs iniciales). Esto permite realizar pruebas en caliente y demostraciones en vivo de manera inmediata.

---

## ⚠️ Robustez y Validación de Datos

* **Sintaxis de Rutas**: Las rutas ingresadas en `mkdir` o `create-bot` deben comenzar estrictamente con `/Raiz` y estructurarse como rutas absolutas válidas sin caracteres especiales o barras finales redundantes.
* **ID Único de Bots**: Los IDs deben ser alfanuméricos y son validados contra duplicados en tiempo $O(\log N)$ gracias al índice AVL.
* **Marcas de Tiempo**: El comando `log-range` valida que las marcas de tiempo cumplan estrictamente con el estándar ISO 8601 (`YYYY-MM-DDTHH:MM:SS`) y que la fecha de inicio sea menor o igual que la de fin.
* **Manejo de Errores de Comandos**: Cualquier búsqueda fallida de ID registra de manera automática un evento `"ID_NOT_FOUND"` en el log de auditoría.

---

## 🚀 Instrucciones de Ejecución

Para iniciar la interfaz interactiva de GEMINI MESH, abre tu terminal favorita en el directorio del proyecto y ejecuta:

```bash
python main.py
```

### Script de Pruebas Unitarias Estructurales
Para verificar de manera automatizada que las rotaciones del AVL, las inserciones del Árbol B y las propiedades de la Lista Enlazada son 100% correctas:

```bash
# Nota: Puedes ejecutar el validador estructural interno desde la carpeta del proyecto
python -c "import sys; sys.path.append('.'); import test_mesh; test_mesh.run_tests()"
```
