from pathlib import Path

import cv2
import numpy as np
import pytesseract
from PIL import Image


# Si Windows no reconoce Tesseract, descomenta y ajusta esta línea:
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


def leer_texto_desde_imagen(imagen_pil: Image.Image) -> str:
    """Recibe una imagen PIL desde Streamlit y devuelve el texto detectado por OCR."""
    imagen_preprocesada = preprocesar_imagen_para_ocr(imagen_pil)

    configuracion = "--oem 3 --psm 6"
    texto = pytesseract.image_to_string(
        imagen_preprocesada,
        lang="spa+eng",
        config=configuracion,
    )

    return texto.strip()


def preprocesar_imagen_para_ocr(imagen_pil: Image.Image) -> Image.Image:
    """Mejora contraste y nitidez del texto antes de enviarlo a Tesseract."""
    imagen_rgb = imagen_pil.convert("RGB")
    arreglo = np.array(imagen_rgb)

    imagen_bgr = cv2.cvtColor(arreglo, cv2.COLOR_RGB2BGR)

    alto, ancho = imagen_bgr.shape[:2]
    factor_escala = 2 if max(alto, ancho) < 1600 else 1

    if factor_escala > 1:
        imagen_bgr = cv2.resize(
            imagen_bgr,
            None,
            fx=factor_escala,
            fy=factor_escala,
            interpolation=cv2.INTER_CUBIC,
        )

    imagen_gris = cv2.cvtColor(imagen_bgr, cv2.COLOR_BGR2GRAY)

    imagen_suavizada = cv2.GaussianBlur(imagen_gris, (3, 3), 0)

    imagen_binaria = cv2.adaptiveThreshold(
        imagen_suavizada,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        31,
        11,
    )

    return Image.fromarray(imagen_binaria)


def guardar_imagen_temporal(imagen_pil: Image.Image, ruta_destino: str | Path) -> Path:
    ruta = Path(ruta_destino)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    imagen_pil.save(ruta)
    return ruta
