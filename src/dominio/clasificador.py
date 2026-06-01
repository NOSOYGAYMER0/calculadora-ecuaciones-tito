from enum import StrEnum

from src.dominio.utilidades_texto import normalizar_texto


class TipoEjercicio(StrEnum):
    AUTOMATICO = "automático"
    CRECIMIENTO_POBLACIONAL = "crecimiento_poblacional"
    DECAIMIENTO_RADIACTIVO = "decaimiento_radiactivo"
    ENFRIAMIENTO_NEWTON = "enfriamiento_newton"
    MEZCLAS = "mezclas"
    INTERES_COMPUESTO = "interes_compuesto"
    ABSORCION_MEDICAMENTO = "absorcion_medicamento"
    CRECIMIENTO_ENTRADA_CONSTANTE = "crecimiento_entrada_constante"
    DESCARGA_CAPACITOR = "descarga_capacitor"
    CAIDA_RESISTENCIA_AIRE = "caida_resistencia_aire"
    INTENSIDAD_LUZ = "intensidad_luz"
    CARBONO_14 = "carbono_14"
    DESCONOCIDO = "desconocido"


NOMBRES_VISIBLES: dict[TipoEjercicio, str] = {
    TipoEjercicio.AUTOMATICO: "Automático",
    TipoEjercicio.CRECIMIENTO_POBLACIONAL: "Crecimiento poblacional",
    TipoEjercicio.DECAIMIENTO_RADIACTIVO: "Decaimiento radiactivo",
    TipoEjercicio.ENFRIAMIENTO_NEWTON: "Enfriamiento - Ley de Newton",
    TipoEjercicio.MEZCLAS: "Mezclas",
    TipoEjercicio.INTERES_COMPUESTO: "Interés compuesto continuo",
    TipoEjercicio.ABSORCION_MEDICAMENTO: "Absorción de medicamento",
    TipoEjercicio.CRECIMIENTO_ENTRADA_CONSTANTE: "Crecimiento con entrada constante",
    TipoEjercicio.DESCARGA_CAPACITOR: "Descarga de capacitor RC",
    TipoEjercicio.CAIDA_RESISTENCIA_AIRE: "Caída con resistencia del aire",
    TipoEjercicio.INTENSIDAD_LUZ: "Intensidad de luz",
    TipoEjercicio.CARBONO_14: "Carbono 14",
    TipoEjercicio.DESCONOCIDO: "Desconocido",
}


def identificar_tipo_ejercicio(texto: str) -> TipoEjercicio:
    texto_normalizado = normalizar_texto(texto)

    reglas: list[tuple[TipoEjercicio, tuple[str, ...]]] = [
        (TipoEjercicio.CARBONO_14, ("carbono 14", "carbono-14", "c14", "c-14")),
        (TipoEjercicio.MEZCLAS, ("tanque", "sal", "kg/l", "l/min")),
        (TipoEjercicio.ENFRIAMIENTO_NEWTON, ("newton", "enfria", "ambiente", "temperatura")),
        (TipoEjercicio.DESCARGA_CAPACITOR, ("capacitor", "coulomb", "coulombs", "rc")),
        (TipoEjercicio.CAIDA_RESISTENCIA_AIRE, ("resistencia del aire", "dv/dt", "velocidad limite", "g - kv")),
        (TipoEjercicio.INTENSIDAD_LUZ, ("intensidad", "luz", "rayo")),
        (TipoEjercicio.INTERES_COMPUESTO, ("inversion", "interes", "capital", "monto")),
        (TipoEjercicio.ABSORCION_MEDICAMENTO, ("medicamento", "concentracion", "mg")),
        (TipoEjercicio.CRECIMIENTO_ENTRADA_CONSTANTE, ("entrada constante", "recibe", "individuos por ano", "individuos por año")),
        (TipoEjercicio.DECAIMIENTO_RADIACTIVO, ("radiactiva", "radioactiva", "desintegra", "vida media")),
        (TipoEjercicio.CRECIMIENTO_POBLACIONAL, ("poblacion", "habitantes", "crece proporcionalmente")),
    ]

    for tipo, palabras_clave in reglas:
        if any(palabra_clave in texto_normalizado for palabra_clave in palabras_clave):
            return tipo

    return TipoEjercicio.DESCONOCIDO
