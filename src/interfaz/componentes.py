import re

import streamlit as st

from src.dominio.clasificador import NOMBRES_VISIBLES, TipoEjercicio


def seleccionar_tipo_ejercicio() -> TipoEjercicio:
    opciones = [
        TipoEjercicio.AUTOMATICO,
        TipoEjercicio.CRECIMIENTO_POBLACIONAL,
        TipoEjercicio.DECAIMIENTO_RADIACTIVO,
        TipoEjercicio.ENFRIAMIENTO_NEWTON,
        TipoEjercicio.MEZCLAS,
        TipoEjercicio.INTERES_COMPUESTO,
        TipoEjercicio.ABSORCION_MEDICAMENTO,
        TipoEjercicio.CRECIMIENTO_ENTRADA_CONSTANTE,
        TipoEjercicio.DESCARGA_CAPACITOR,
        TipoEjercicio.CAIDA_RESISTENCIA_AIRE,
        TipoEjercicio.INTENSIDAD_LUZ,
        TipoEjercicio.CARBONO_14,
    ]

    opcion = st.selectbox(
        "Tipo de ejercicio",
        options=opciones,
        format_func=lambda tipo: NOMBRES_VISIBLES[tipo],
        help="Usa Automático o selecciona el tipo manualmente si el OCR se equivoca.",
    )

    return opcion


def mostrar_advertencias(advertencias: list[str]) -> None:
    for advertencia in advertencias:
        st.warning(advertencia)


def mostrar_parametros(parametros: dict[str, object]) -> None:
    if not parametros:
        st.info("No hay parámetros detectados.")
        return

    st.subheader("Parámetros detectados")
    for clave, valor in parametros.items():
        st.write(f"**{clave}:** {valor}")


def mostrar_guia_lateral() -> None:
    with st.sidebar:
        st.title("Guía rápida")
        st.markdown(
            """
            **Flujo recomendado**

            1. Sube una foto clara.
            2. Lee el texto con OCR.
            3. Corrige el texto manualmente.
            4. Selecciona el tipo si hace falta.
            5. Resuelve y descarga.

            **Consejo:** si el ejercicio tiene fórmulas, revisa que `dP/dt`, `k`, `t`, porcentajes y números hayan quedado bien.
            """
        )

        st.divider()

        st.markdown(
            """
            **Ejemplos manuales**

            Carbono 14:

            `Un fósil conserva el 25% de carbono 14. Vida media 5730 años.`

            Crecimiento:

            `Inicialmente hay 500 habitantes y después de 4 años hay 900. Calcule al cabo de 8 años.`
            """
        )



def renderizar_desarrollo_matematico(desarrollo_markdown: str) -> None:
    """
    Renderiza el desarrollo matemático separando texto normal y bloques LaTeX.

    Streamlit no siempre interpreta correctamente los delimitadores \[ ... \]
    dentro de st.markdown(). Esta función detecta esos bloques y los envía a
    st.latex(), logrando una visualización matemática grande, centrada y limpia.
    """
    if not desarrollo_markdown.strip():
        st.info("No hay desarrollo para mostrar.")
        return

    patron_bloque_latex = re.compile(r"\\\[(.*?)\\\]", re.DOTALL)
    posicion_actual = 0

    for coincidencia in patron_bloque_latex.finditer(desarrollo_markdown):
        texto_previo = desarrollo_markdown[posicion_actual:coincidencia.start()].strip()
        formula_latex = coincidencia.group(1).strip()

        if texto_previo:
            texto_previo = convertir_latex_inline_a_markdown(texto_previo)
            st.markdown(texto_previo)

        if formula_latex:
            st.latex(formula_latex)

        posicion_actual = coincidencia.end()

    texto_restante = desarrollo_markdown[posicion_actual:].strip()
    if texto_restante:
        texto_restante = convertir_latex_inline_a_markdown(texto_restante)
        st.markdown(texto_restante)


def convertir_latex_inline_a_markdown(texto: str) -> str:
    """
    Convierte fórmulas inline escritas como \( ... \) al formato $ ... $,
    que Streamlit suele mostrar mejor dentro de st.markdown().
    """
    return re.sub(r"\\\((.*?)\\\)", r"$\1$", texto, flags=re.DOTALL)
