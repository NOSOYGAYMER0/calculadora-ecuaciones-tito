import re
import unicodedata


def normalizar_texto(texto: str) -> str:
    """Convierte texto a una forma estable para clasificar enunciados."""
    texto_normalizado = texto.lower()
    texto_normalizado = unicodedata.normalize("NFD", texto_normalizado)
    texto_normalizado = "".join(
        caracter
        for caracter in texto_normalizado
        if unicodedata.category(caracter) != "Mn"
    )
    texto_normalizado = texto_normalizado.replace(",", ".")
    texto_normalizado = texto_normalizado.replace("−", "-")
    texto_normalizado = texto_normalizado.replace("–", "-")
    texto_normalizado = texto_normalizado.replace("—", "-")
    texto_normalizado = re.sub(r"\s+", " ", texto_normalizado).strip()
    return texto_normalizado


def extraer_numeros(texto: str) -> list[float]:
    """Extrae números enteros o decimales, incluyendo porcentajes escritos con punto decimal."""
    texto_normalizado = normalizar_texto(texto)
    coincidencias = re.findall(r"(?<![a-zA-Z])[-+]?\d+(?:\.\d+)?", texto_normalizado)
    return [float(numero) for numero in coincidencias]


def buscar_numero_por_patron(texto: str, patron: str) -> float | None:
    texto_normalizado = normalizar_texto(texto)
    coincidencia = re.search(patron, texto_normalizado)
    if not coincidencia:
        return None
    try:
        return float(coincidencia.group(1))
    except (ValueError, IndexError):
        return None


def formatear_numero(valor: object, decimales: int = 6) -> str:
    try:
        numero = float(valor)
        if abs(numero - round(numero)) < 10 ** (-decimales):
            return str(int(round(numero)))
        return f"{numero:.{decimales}f}".rstrip("0").rstrip(".")
    except (TypeError, ValueError):
        return str(valor)
