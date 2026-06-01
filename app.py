import streamlit as st
from PIL import Image

from src.dominio.clasificador import NOMBRES_VISIBLES, TipoEjercicio
from src.dominio.solucionador import resolver_texto
from src.interfaz.componentes import (
    mostrar_advertencias,
    mostrar_guia_lateral,
    mostrar_parametros,
    renderizar_desarrollo_matematico,
    seleccionar_tipo_ejercicio,
)
from src.ocr.lector_imagen import leer_texto_desde_imagen, preprocesar_imagen_para_ocr


st.set_page_config(
    page_title="Solucionador de Ecuaciones Diferenciales",
    page_icon="📘",
    layout="wide",
)

mostrar_guia_lateral()

st.title("📘 Solucionador avanzado de ecuaciones diferenciales")
st.caption("Python + Streamlit + OCR + SymPy")

st.markdown(
    """
    <style>
    .stMarkdown h3 {
        margin-top: 1.2rem;
        margin-bottom: 0.8rem;
    }
    div[data-testid="stLatex"] {
        background: #ffffff;
        border: 1px solid rgba(49, 51, 63, 0.15);
        border-radius: 14px;
        padding: 16px 20px;
        margin: 10px 0 18px 0;
        overflow-x: auto;
        box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
    }
    div[data-testid="stLatex"] p {
        font-size: 1.25rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
Esta aplicación permite subir una foto, extraer el texto, corregirlo manualmente y resolver ejercicios
del taller de ecuaciones diferenciales o del modelo de Carbono 14.
"""
)

if "texto_detectado" not in st.session_state:
    st.session_state.texto_detectado = ""

if "texto_corregido" not in st.session_state:
    st.session_state.texto_corregido = ""

columna_imagen, columna_texto = st.columns([1, 1.2])

with columna_imagen:
    st.subheader("1. Foto del ejercicio")

    archivo = st.file_uploader(
        "Sube una imagen",
        type=["png", "jpg", "jpeg"],
        help="Formatos soportados: PNG, JPG y JPEG.",
    )

    imagen = None

    if archivo is not None:
        imagen = Image.open(archivo)
        st.image(imagen, caption="Imagen original", use_container_width=True)

        with st.expander("Ver imagen preprocesada para OCR"):
            imagen_preprocesada = preprocesar_imagen_para_ocr(imagen)
            st.image(imagen_preprocesada, caption="Imagen mejorada para OCR", use_container_width=True)

        if st.button("Leer texto desde imagen", type="primary"):
            with st.spinner("Leyendo texto con OCR..."):
                try:
                    texto_detectado = leer_texto_desde_imagen(imagen)
                    st.session_state.texto_detectado = texto_detectado
                    st.session_state.texto_corregido = texto_detectado
                    st.success("Texto extraído. Ahora revísalo y corrígelo si hace falta.")
                except Exception as error:
                    st.error(f"No se pudo leer la imagen: {error}")

    else:
        st.info("También puedes escribir el enunciado manualmente en el panel derecho.")

with columna_texto:
    st.subheader("2. Corrección manual del texto")

    texto_corregido = st.text_area(
        "Texto detectado o escrito manualmente",
        key="texto_corregido",
        height=260,
        placeholder=(
            "Ejemplo: Inicialmente hay 500 habitantes y después de 4 años hay 900. "
            "Calcule la población al cabo de 8 años."
        ),
    )

    tipo_seleccionado = seleccionar_tipo_ejercicio()

    with st.form("formulario_resolucion"):
        mostrar_detalle = st.checkbox("Mostrar desarrollo paso a paso", value=True)
        boton_resolver = st.form_submit_button("Resolver ejercicio", type="primary")

if boton_resolver:
    resultado = resolver_texto(texto_corregido, tipo_seleccionado)

    st.divider()
    st.header("3. Resultado")

    st.write(f"**Tipo usado:** {NOMBRES_VISIBLES.get(TipoEjercicio(resultado.tipo_ejercicio), resultado.tipo_ejercicio)}")

    if resultado.advertencias:
        mostrar_advertencias(resultado.advertencias)

    mostrar_parametros(resultado.parametros_detectados)

    if mostrar_detalle:
        st.subheader("Desarrollo matemático")
        renderizar_desarrollo_matematico(resultado.desarrollo_markdown)
    else:
        st.info("El desarrollo paso a paso está oculto. Actívalo antes de resolver si deseas verlo.")

    solucion_txt = resultado.exportar_como_texto()

    st.download_button(
        label="Descargar solución en TXT",
        data=solucion_txt,
        file_name="solucion_ecuacion_diferencial.txt",
        mime="text/plain",
    )

st.divider()

with st.expander("Ejercicios rápidos de prueba"):
    ejemplo = st.radio(
        "Carga un ejemplo en el cuadro de texto",
        options=[
            "Ninguno",
            "Crecimiento poblacional",
            "Decaimiento radiactivo",
            "Enfriamiento de Newton",
            "Mezclas",
            "Carbono 14 con porcentaje",
        ],
    )

    ejemplos = {
        "Crecimiento poblacional": "La población de una comunidad crece proporcionalmente. Inicialmente hay 500 habitantes y después de 4 años hay 900. Calcule la población al cabo de 8 años.",
        "Decaimiento radiactivo": "Una sustancia radiactiva inicialmente tiene 100 g y después de 5 horas quedan 60 g. Determine A(t) y la vida media.",
        "Enfriamiento de Newton": "Un objeto se enfría en un ambiente de 20°C. Inicialmente está a 80°C y a los 10 minutos está a 50°C. Determine la temperatura en 20 minutos.",
        "Mezclas": "Un tanque contiene 100 L de agua con 10 kg de sal. Entra agua salada con 0.5 kg/L a razón de 5 L/min y sale a la misma razón. Determine A(t) y el límite.",
        "Carbono 14 con porcentaje": "Un fósil conserva el 25% de carbono 14. La vida media del carbono 14 es 5730 años. Calcule la edad aproximada.",
    }

    if ejemplo != "Ninguno" and st.button("Usar este ejemplo"):
        st.session_state.texto_corregido = ejemplos[ejemplo]
        st.rerun()
