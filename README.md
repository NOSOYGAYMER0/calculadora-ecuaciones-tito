# Solucionador Avanzado de Ecuaciones Diferenciales

Aplicación en Python + Streamlit que permite:

1. Subir una foto del ejercicio.
2. Extraer texto con OCR.
3. Corregir manualmente el texto detectado.
4. Seleccionar el tipo de ejercicio si el clasificador automático falla.
5. Resolver ejercicios del taller de ecuaciones diferenciales y el modelo de Carbono 14.
6. Descargar la solución en formato `.txt`.

## Tipos soportados

- Crecimiento poblacional.
- Decaimiento radiactivo.
- Enfriamiento por Ley de Newton.
- Mezclas.
- Interés compuesto continuo.
- Absorción de medicamento.
- Crecimiento con entrada constante.
- Descarga de capacitor RC.
- Caída con resistencia del aire.
- Intensidad de luz.
- Carbono 14.

## Instalación

```bash
python -m venv entorno_virtual
```

### Windows PowerShell

```bash
.\entorno_virtual\Scripts\Activate.ps1
```

### Git Bash

```bash
source entorno_virtual/Scripts/activate
```

Instala dependencias:

```bash
pip install -r requirements.txt
```

## Importante: instalación de Tesseract OCR en Windows

`pytesseract` es el conector de Python, pero también debes instalar el programa Tesseract OCR en Windows.

Ruta común:

```text
C:\Program Files\Tesseract-OCR\tesseract.exe
```

Si la aplicación no detecta Tesseract, edita el archivo:

```text
src/ocr/lector_imagen.py
```

y descomenta esta línea:

```python
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
```

## Ejecutar

```bash
streamlit run app.py
```

## Consejos para mejores fotos

- Toma la foto con buena iluminación.
- Evita sombras.
- Coloca el papel recto.
- Usa fondo claro.
- Recorta la imagen para que solo aparezca el ejercicio.
- Si el OCR se equivoca, corrige el texto en el cuadro editable antes de resolver.

## Limitación profesional

Este sistema resuelve ejercicios con estructura parecida al taller. No reemplaza un motor matemático universal para cualquier ecuación manuscrita. Para letra manuscrita compleja se necesitaría un OCR matemático especializado.
