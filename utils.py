import re
import datetime

class Style:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    UNDERLINE = "\033[4m"
    
    # Colores de Texto
    CYAN = "\033[36m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    RED = "\033[31m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    WHITE = "\033[37m"
    
    # Fondos
    BG_CYAN = "\033[46m"
    BG_BLUE = "\033[44m"
    BG_RED = "\033[41m"
    BG_GREEN = "\033[42m"


def clean_command_args(line: str) -> list[str]:
    """
    Parsea la línea de comandos, separando por espacios pero manteniendo
    agrupadas las cadenas de texto delimitadas por comillas dobles o simples.
    Remueve las comillas una vez separado.
    """
    raw_args = re.findall(r'(?:[^\s"\']|"[^"]*"|\'[^\']*\')+', line)
    return [arg.strip('"\'') for arg in raw_args]


def validate_path_syntax(path: str) -> bool:
    """
    Valiga la sintaxis de una ruta de categorías.
    Debe comenzar con /Raiz, no terminar en / y contener letras, números, guiones y barras.
    """
    if not path.startswith("/Raiz"):
        return False
    if path != "/Raiz" and path.endswith("/"):
        return False
    pattern = r'^/Raiz(?:/[a-zA-Z0-9_\-]+)*$'
    return bool(re.match(pattern, path))


def validate_id_syntax(bot_id: str) -> bool:
    """Valida la sintaxis del ID del chatbot. Debe ser alfanumérico con guión bajo, sin espacios."""
    pattern = r'^[a-zA-Z0-9_\-]+$'
    return bool(re.match(pattern, bot_id))


def validate_timestamp_format(timestamp: str) -> bool:
    """Valida que una cadena cumpla con el formato de fecha ISO 8601 YYYY-MM-DDTHH:MM:SS."""
    try:
        datetime.datetime.strptime(timestamp, "%Y-%m-%dT%H:%M:%S")
        return True
    except ValueError:
        return False


def get_current_timestamp() -> str:
    """Retorna la fecha y hora actual en el formato estándar del sistema."""
    return datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
