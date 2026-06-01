import re

import sympy as sp

from src.dominio.clasificador import TipoEjercicio, identificar_tipo_ejercicio
from src.dominio.modelos import ResultadoSolucion
from src.dominio.utilidades_texto import (
    buscar_numero_por_patron,
    extraer_numeros,
    formatear_numero,
    normalizar_texto,
)


def resolver_texto(texto: str, tipo_forzado: TipoEjercicio = TipoEjercicio.AUTOMATICO) -> ResultadoSolucion:
    if not texto.strip():
        return ResultadoSolucion(
            tipo_ejercicio=TipoEjercicio.DESCONOCIDO.value,
            texto_analizado=texto,
            desarrollo_markdown="No hay texto para resolver.",
            advertencias=["Sube una imagen o escribe el enunciado manualmente."],
        )

    tipo = identificar_tipo_ejercicio(texto) if tipo_forzado == TipoEjercicio.AUTOMATICO else tipo_forzado

    solucionadores = {
        TipoEjercicio.CRECIMIENTO_POBLACIONAL: resolver_crecimiento_poblacional,
        TipoEjercicio.DECAIMIENTO_RADIACTIVO: resolver_decaimiento_radiactivo,
        TipoEjercicio.ENFRIAMIENTO_NEWTON: resolver_enfriamiento_newton,
        TipoEjercicio.MEZCLAS: resolver_mezclas,
        TipoEjercicio.INTERES_COMPUESTO: resolver_interes_compuesto,
        TipoEjercicio.ABSORCION_MEDICAMENTO: resolver_absorcion_medicamento,
        TipoEjercicio.CRECIMIENTO_ENTRADA_CONSTANTE: resolver_crecimiento_entrada_constante,
        TipoEjercicio.DESCARGA_CAPACITOR: resolver_descarga_capacitor,
        TipoEjercicio.CAIDA_RESISTENCIA_AIRE: resolver_caida_resistencia_aire,
        TipoEjercicio.INTENSIDAD_LUZ: resolver_intensidad_luz,
        TipoEjercicio.CARBONO_14: resolver_carbono_14,
    }

    solucionador = solucionadores.get(tipo)
    if solucionador is None:
        return ResultadoSolucion(
            tipo_ejercicio=TipoEjercicio.DESCONOCIDO.value,
            texto_analizado=texto,
            desarrollo_markdown=(
                "No pude identificar el tipo de ejercicio. Corrige el texto detectado "
                "o selecciona manualmente el tipo de ejercicio en la interfaz."
            ),
            advertencias=[
                "El OCR puede fallar si la imagen está borrosa, inclinada o escrita a mano.",
                "Selecciona manualmente el tipo de ejercicio para evitar depender del clasificador automático.",
            ],
        )

    return solucionador(texto)


def resolver_crecimiento_poblacional(texto: str) -> ResultadoSolucion:
    numeros = extraer_numeros(texto)
    advertencias: list[str] = []

    poblacion_inicial = _obtener_numero(numeros, 0, 500, advertencias, "población inicial")
    tiempo_referencia = _obtener_numero(numeros, 1, 4, advertencias, "tiempo de referencia")
    poblacion_referencia = _obtener_numero(numeros, 2, 900, advertencias, "población de referencia")
    tiempo_consulta = _obtener_numero(numeros, 3, 8, advertencias, "tiempo solicitado")

    t = sp.symbols("t", real=True)
    k = sp.log(sp.Rational(str(poblacion_referencia)) / sp.Rational(str(poblacion_inicial))) / sp.Rational(str(tiempo_referencia))
    funcion = poblacion_inicial * sp.exp(k * t)
    valor = funcion.subs(t, tiempo_consulta)

    desarrollo = f"""
### Crecimiento poblacional

**Modelo diferencial**

\\[
\\frac{{dP}}{{dt}} = kP
\\]

**Solución general**

\\[
P(t)=Ce^{{kt}}
\\]

Como \\(P(0)={formatear_numero(poblacion_inicial)}\\), entonces:

\\[
P(t)={formatear_numero(poblacion_inicial)}e^{{kt}}
\\]

Usando \\(P({formatear_numero(tiempo_referencia)})={formatear_numero(poblacion_referencia)}\\):

\\[
k=\\frac{{\\ln({formatear_numero(poblacion_referencia)}/{formatear_numero(poblacion_inicial)})}}{{{formatear_numero(tiempo_referencia)}}}
\\]

\\[
k \\approx {sp.N(k, 6)}
\\]

**Función particular**

\\[
P(t)={sp.latex(sp.simplify(funcion))}
\\]

**Resultado solicitado**

\\[
P({formatear_numero(tiempo_consulta)}) \\approx {sp.N(valor, 6)}
\\]
"""
    return ResultadoSolucion(
        tipo_ejercicio=TipoEjercicio.CRECIMIENTO_POBLACIONAL.value,
        texto_analizado=texto,
        desarrollo_markdown=desarrollo,
        parametros_detectados={
            "poblacion_inicial": poblacion_inicial,
            "tiempo_referencia": tiempo_referencia,
            "poblacion_referencia": poblacion_referencia,
            "tiempo_consulta": tiempo_consulta,
            "k": sp.N(k, 8),
        },
        advertencias=advertencias,
    )


def resolver_decaimiento_radiactivo(texto: str) -> ResultadoSolucion:
    numeros = extraer_numeros(texto)
    advertencias: list[str] = []

    cantidad_inicial = _obtener_numero(numeros, 0, 100, advertencias, "cantidad inicial")
    tiempo_referencia = _obtener_numero(numeros, 1, 5, advertencias, "tiempo de referencia")
    cantidad_referencia = _obtener_numero(numeros, 2, 60, advertencias, "cantidad restante")

    t = sp.symbols("t", real=True)
    k = sp.log(sp.Rational(str(cantidad_referencia)) / sp.Rational(str(cantidad_inicial))) / sp.Rational(str(tiempo_referencia))
    funcion = cantidad_inicial * sp.exp(k * t)
    vida_media = sp.log(sp.Rational(1, 2)) / k

    desarrollo = f"""
### Decaimiento radiactivo

**Modelo diferencial**

\\[
\\frac{{dA}}{{dt}} = kA, \\quad k<0
\\]

**Solución general**

\\[
A(t)=Ce^{{kt}}
\\]

Como \\(A(0)={formatear_numero(cantidad_inicial)}\\):

\\[
A(t)={formatear_numero(cantidad_inicial)}e^{{kt}}
\\]

Con \\(A({formatear_numero(tiempo_referencia)})={formatear_numero(cantidad_referencia)}\\):

\\[
k=\\frac{{\\ln({formatear_numero(cantidad_referencia)}/{formatear_numero(cantidad_inicial)})}}{{{formatear_numero(tiempo_referencia)}}}
\\]

\\[
k \\approx {sp.N(k, 6)}
\\]

**Función particular**

\\[
A(t)={sp.latex(sp.simplify(funcion))}
\\]

**Vida media**

\\[
t_{{1/2}}=\\frac{{\\ln(1/2)}}{{k}}
\\]

\\[
t_{{1/2}} \\approx {sp.N(vida_media, 6)}
\\]
"""
    return ResultadoSolucion(
        tipo_ejercicio=TipoEjercicio.DECAIMIENTO_RADIACTIVO.value,
        texto_analizado=texto,
        desarrollo_markdown=desarrollo,
        parametros_detectados={
            "cantidad_inicial": cantidad_inicial,
            "tiempo_referencia": tiempo_referencia,
            "cantidad_referencia": cantidad_referencia,
            "k": sp.N(k, 8),
            "vida_media": sp.N(vida_media, 8),
        },
        advertencias=advertencias,
    )


def resolver_enfriamiento_newton(texto: str) -> ResultadoSolucion:
    numeros = extraer_numeros(texto)
    advertencias: list[str] = []

    temperatura_ambiente = _obtener_numero(numeros, 0, 20, advertencias, "temperatura ambiente")
    temperatura_inicial = _obtener_numero(numeros, 1, 80, advertencias, "temperatura inicial")
    tiempo_referencia = _obtener_numero(numeros, 2, 10, advertencias, "tiempo de referencia")
    temperatura_referencia = _obtener_numero(numeros, 3, 50, advertencias, "temperatura de referencia")
    tiempo_consulta = _obtener_numero(numeros, 4, 20, advertencias, "tiempo solicitado")

    t = sp.symbols("t", real=True)
    diferencia_inicial = temperatura_inicial - temperatura_ambiente
    diferencia_referencia = temperatura_referencia - temperatura_ambiente

    if diferencia_inicial == 0 or diferencia_referencia <= 0:
        advertencias.append("Las temperaturas detectadas producen una razón inválida para el logaritmo.")
        diferencia_inicial = 60
        diferencia_referencia = 30

    k = sp.log(sp.Rational(str(diferencia_referencia)) / sp.Rational(str(diferencia_inicial))) / sp.Rational(str(tiempo_referencia))
    funcion = temperatura_ambiente + diferencia_inicial * sp.exp(k * t)
    valor = funcion.subs(t, tiempo_consulta)

    desarrollo = f"""
### Enfriamiento por Ley de Newton

**Modelo diferencial**

\\[
\\frac{{dT}}{{dt}}=k(T-T_a)
\\]

Donde \\(T_a\\) es la temperatura ambiente.

**Solución general**

\\[
T(t)=T_a + Ce^{{kt}}
\\]

Con los datos:

\\[
T_a={formatear_numero(temperatura_ambiente)}, \\quad T(0)={formatear_numero(temperatura_inicial)}
\\]

Entonces:

\\[
T(t)={formatear_numero(temperatura_ambiente)} + {formatear_numero(diferencia_inicial)}e^{{kt}}
\\]

Usando \\(T({formatear_numero(tiempo_referencia)})={formatear_numero(temperatura_referencia)}\\):

\\[
k=\\frac{{\\ln\\left(\\frac{{{formatear_numero(temperatura_referencia)}-{formatear_numero(temperatura_ambiente)}}}{{{formatear_numero(temperatura_inicial)}-{formatear_numero(temperatura_ambiente)}}}\\right)}}{{{formatear_numero(tiempo_referencia)}}}
\\]

\\[
k \\approx {sp.N(k, 6)}
\\]

**Función particular**

\\[
T(t)={sp.latex(sp.simplify(funcion))}
\\]

**Resultado solicitado**

\\[
T({formatear_numero(tiempo_consulta)}) \\approx {sp.N(valor, 6)}
\\]
"""
    return ResultadoSolucion(
        tipo_ejercicio=TipoEjercicio.ENFRIAMIENTO_NEWTON.value,
        texto_analizado=texto,
        desarrollo_markdown=desarrollo,
        parametros_detectados={
            "temperatura_ambiente": temperatura_ambiente,
            "temperatura_inicial": temperatura_inicial,
            "tiempo_referencia": tiempo_referencia,
            "temperatura_referencia": temperatura_referencia,
            "tiempo_consulta": tiempo_consulta,
            "k": sp.N(k, 8),
        },
        advertencias=advertencias,
    )


def resolver_mezclas(texto: str) -> ResultadoSolucion:
    numeros = extraer_numeros(texto)
    advertencias: list[str] = []

    volumen = _obtener_numero(numeros, 0, 100, advertencias, "volumen del tanque")
    sal_inicial = _obtener_numero(numeros, 1, 10, advertencias, "sal inicial")
    concentracion_entrada = _obtener_numero(numeros, 2, 0.5, advertencias, "concentración de entrada")
    flujo_entrada = _obtener_numero(numeros, 3, 5, advertencias, "flujo de entrada")
    flujo_salida = _obtener_numero(numeros, 4, flujo_entrada, advertencias, "flujo de salida")

    t = sp.symbols("t", real=True)
    tasa_entrada = sp.Rational(str(concentracion_entrada)) * sp.Rational(str(flujo_entrada))
    coeficiente_salida = sp.Rational(str(flujo_salida)) / sp.Rational(str(volumen))
    equilibrio = tasa_entrada / coeficiente_salida
    funcion = equilibrio + (sp.Rational(str(sal_inicial)) - equilibrio) * sp.exp(-coeficiente_salida * t)
    limite = sp.limit(funcion, t, sp.oo)

    desarrollo = f"""
### Mezclas

**Modelo diferencial**

\\[
\\frac{{dA}}{{dt}}=\\text{{sal que entra}}-\\text{{sal que sale}}
\\]

La sal que entra es:

\\[
({formatear_numero(concentracion_entrada)})({formatear_numero(flujo_entrada)})={sp.N(tasa_entrada, 6)}
\\]

La concentración dentro del tanque es \\(A(t)/{formatear_numero(volumen)}\\), por eso la sal que sale es:

\\[
\\frac{{A(t)}}{{{formatear_numero(volumen)}}}({formatear_numero(flujo_salida)})
\\]

Entonces:

\\[
\\frac{{dA}}{{dt}}={sp.N(tasa_entrada, 6)}-{sp.N(coeficiente_salida, 6)}A
\\]

**Función particular**

\\[
A(t)={sp.latex(sp.simplify(funcion))}
\\]

**Límite cuando \\(t \\to \\infty\\)**

\\[
\\lim_{{t\\to\\infty}}A(t)={sp.N(limite, 6)}
\\]
"""
    return ResultadoSolucion(
        tipo_ejercicio=TipoEjercicio.MEZCLAS.value,
        texto_analizado=texto,
        desarrollo_markdown=desarrollo,
        parametros_detectados={
            "volumen": volumen,
            "sal_inicial": sal_inicial,
            "concentracion_entrada": concentracion_entrada,
            "flujo_entrada": flujo_entrada,
            "flujo_salida": flujo_salida,
            "tasa_entrada": sp.N(tasa_entrada, 8),
            "limite": sp.N(limite, 8),
        },
        advertencias=advertencias,
    )


def resolver_interes_compuesto(texto: str) -> ResultadoSolucion:
    numeros = extraer_numeros(texto)
    advertencias: list[str] = []

    capital_inicial = _obtener_numero(numeros, 0, 2000, advertencias, "capital inicial")
    tasa_porcentaje = _obtener_numero(numeros, 1, 6, advertencias, "tasa porcentual")
    tiempo_consulta = _obtener_numero(numeros, 2, 5, advertencias, "tiempo solicitado")

    t = sp.symbols("t", real=True)
    tasa_decimal = sp.Rational(str(tasa_porcentaje)) / 100
    funcion = capital_inicial * sp.exp(tasa_decimal * t)
    monto = funcion.subs(t, tiempo_consulta)

    desarrollo = f"""
### Interés compuesto continuo

**Modelo diferencial**

\\[
\\frac{{dS}}{{dt}}=rS
\\]

Con \\(S(0)={formatear_numero(capital_inicial)}\\) y \\(r={formatear_numero(tasa_porcentaje)}\\%={sp.N(tasa_decimal, 6)}\\):

\\[
S(t)={sp.latex(sp.simplify(funcion))}
\\]

**Monto solicitado**

\\[
S({formatear_numero(tiempo_consulta)})\\approx {sp.N(monto, 6)}
\\]
"""
    return ResultadoSolucion(
        tipo_ejercicio=TipoEjercicio.INTERES_COMPUESTO.value,
        texto_analizado=texto,
        desarrollo_markdown=desarrollo,
        parametros_detectados={
            "capital_inicial": capital_inicial,
            "tasa_porcentaje": tasa_porcentaje,
            "tasa_decimal": sp.N(tasa_decimal, 8),
            "tiempo_consulta": tiempo_consulta,
            "monto": sp.N(monto, 8),
        },
        advertencias=advertencias,
    )


def resolver_absorcion_medicamento(texto: str) -> ResultadoSolucion:
    numeros = extraer_numeros(texto)
    advertencias: list[str] = []

    concentracion_inicial = _obtener_numero(numeros, 0, 80, advertencias, "concentración inicial")
    tiempo_referencia = _obtener_numero(numeros, 1, 4, advertencias, "tiempo de referencia")
    concentracion_referencia = _obtener_numero(numeros, 2, 50, advertencias, "concentración de referencia")
    concentracion_objetivo = _obtener_numero(numeros, 3, 20, advertencias, "concentración objetivo")

    t = sp.symbols("t", real=True)
    k = sp.log(sp.Rational(str(concentracion_referencia)) / sp.Rational(str(concentracion_inicial))) / sp.Rational(str(tiempo_referencia))
    funcion = concentracion_inicial * sp.exp(k * t)
    tiempo_objetivo = sp.solve(sp.Eq(funcion, concentracion_objetivo), t)[0]

    desarrollo = f"""
### Absorción de medicamento

**Modelo diferencial**

\\[
\\frac{{dC}}{{dt}}=kC, \\quad k<0
\\]

Con \\(C(0)={formatear_numero(concentracion_inicial)}\\):

\\[
C(t)={formatear_numero(concentracion_inicial)}e^{{kt}}
\\]

Usando \\(C({formatear_numero(tiempo_referencia)})={formatear_numero(concentracion_referencia)}\\):

\\[
k=\\frac{{\\ln({formatear_numero(concentracion_referencia)}/{formatear_numero(concentracion_inicial)})}}{{{formatear_numero(tiempo_referencia)}}}
\\]

\\[
k\\approx {sp.N(k, 6)}
\\]

**Función particular**

\\[
C(t)={sp.latex(sp.simplify(funcion))}
\\]

**Tiempo para llegar a \\({formatear_numero(concentracion_objetivo)}\\)**

\\[
t\\approx {sp.N(tiempo_objetivo, 6)}
\\]
"""
    return ResultadoSolucion(
        tipo_ejercicio=TipoEjercicio.ABSORCION_MEDICAMENTO.value,
        texto_analizado=texto,
        desarrollo_markdown=desarrollo,
        parametros_detectados={
            "concentracion_inicial": concentracion_inicial,
            "tiempo_referencia": tiempo_referencia,
            "concentracion_referencia": concentracion_referencia,
            "concentracion_objetivo": concentracion_objetivo,
            "k": sp.N(k, 8),
            "tiempo_objetivo": sp.N(tiempo_objetivo, 8),
        },
        advertencias=advertencias,
    )


def resolver_crecimiento_entrada_constante(texto: str) -> ResultadoSolucion:
    numeros = extraer_numeros(texto)
    texto_normalizado = normalizar_texto(texto)
    advertencias: list[str] = []

    entrada_constante = _obtener_numero(numeros, 0, 50, advertencias, "entrada constante")
    poblacion_inicial = buscar_numero_por_patron(texto_normalizado, r"p\s*\(\s*0\s*\)\s*=\s*([-+]?\d+(?:\.\d+)?)")
    if poblacion_inicial is None:
        numeros_sin_cero = [numero for numero in numeros if abs(numero) > 1e-9]
        poblacion_inicial = numeros_sin_cero[-1] if len(numeros_sin_cero) >= 2 else 100
        if len(numeros_sin_cero) < 2:
            advertencias.append("No detecté P(0); usé P(0)=100 como valor por defecto.")

    t = sp.symbols("t", real=True)
    k = sp.symbols("k", nonzero=True)
    constante = sp.symbols("C")
    solucion_general = constante * sp.exp(k * t) - entrada_constante / k
    valor_constante = sp.solve(sp.Eq(solucion_general.subs(t, 0), poblacion_inicial), constante)[0]
    solucion_particular = sp.simplify(solucion_general.subs(constante, valor_constante))

    desarrollo = f"""
### Crecimiento con entrada constante

**Modelo diferencial**

\\[
\\frac{{dP}}{{dt}}=kP+{formatear_numero(entrada_constante)}
\\]

Esta ecuación no solo crece proporcionalmente a la población, también recibe una entrada fija.

**Solución general**

\\[
P(t)=Ce^{{kt}}-\\frac{{{formatear_numero(entrada_constante)}}}{{k}}
\\]

Con \\(P(0)={formatear_numero(poblacion_inicial)}\\):

\\[
C={sp.latex(valor_constante)}
\\]

**Solución particular**

\\[
P(t)={sp.latex(solucion_particular)}
\\]
"""
    return ResultadoSolucion(
        tipo_ejercicio=TipoEjercicio.CRECIMIENTO_ENTRADA_CONSTANTE.value,
        texto_analizado=texto,
        desarrollo_markdown=desarrollo,
        parametros_detectados={
            "entrada_constante": entrada_constante,
            "poblacion_inicial": poblacion_inicial,
        },
        advertencias=advertencias,
    )


def resolver_descarga_capacitor(texto: str) -> ResultadoSolucion:
    texto_normalizado = normalizar_texto(texto)
    numeros = extraer_numeros(texto)
    advertencias: list[str] = []

    carga_inicial = buscar_numero_por_patron(texto_normalizado, r"q\s*\(\s*0\s*\)\s*=\s*([-+]?\d+(?:\.\d+)?)")
    if carga_inicial is None:
        positivos = [numero for numero in numeros if numero > 1]
        carga_inicial = positivos[0] if positivos else 10
        if not positivos:
            advertencias.append("No detecté q(0); usé q(0)=10 como valor por defecto.")

    carga_objetivo = buscar_numero_por_patron(
        texto_normalizado,
        r"(?:carga\s+(?:es|sea|vale)|cuando\s+la\s+carga\s+es)\s+([-+]?\d+(?:\.\d+)?)",
    )
    if carga_objetivo is None:
        positivos = [numero for numero in numeros if numero > 1 and numero != carga_inicial]
        carga_objetivo = positivos[-1] if positivos else 2
        if not positivos:
            advertencias.append("No detecté la carga objetivo; usé 2 como valor por defecto.")

    t = sp.symbols("t", real=True)
    R, C = sp.symbols("R C", positive=True)
    funcion = carga_inicial * sp.exp(-t / (R * C))
    tiempo_objetivo = sp.solve(sp.Eq(funcion, carga_objetivo), t)[0]

    desarrollo = f"""
### Descarga de capacitor RC

**Modelo diferencial**

\\[
\\frac{{dq}}{{dt}}=-\\frac{{1}}{{RC}}q
\\]

**Solución general**

\\[
q(t)=q_0e^{{-t/(RC)}}
\\]

Con \\(q(0)={formatear_numero(carga_inicial)}\\):

\\[
q(t)={sp.latex(sp.simplify(funcion))}
\\]

Para \\(q(t)={formatear_numero(carga_objetivo)}\\):

\\[
t={sp.latex(sp.simplify(tiempo_objetivo))}
\\]
"""
    return ResultadoSolucion(
        tipo_ejercicio=TipoEjercicio.DESCARGA_CAPACITOR.value,
        texto_analizado=texto,
        desarrollo_markdown=desarrollo,
        parametros_detectados={
            "carga_inicial": carga_inicial,
            "carga_objetivo": carga_objetivo,
            "tiempo_objetivo": tiempo_objetivo,
        },
        advertencias=advertencias,
    )


def resolver_caida_resistencia_aire(texto: str) -> ResultadoSolucion:
    t = sp.symbols("t", real=True)
    g, k, constante = sp.symbols("g k C", positive=True)
    funcion = g / k + constante * sp.exp(-k * t)
    velocidad_limite = sp.limit(funcion, t, sp.oo)

    desarrollo = f"""
### Caída con resistencia del aire

**Modelo diferencial**

\\[
\\frac{{dv}}{{dt}}=g-kv
\\]

**Tipo de ecuación**

Es una ecuación diferencial ordinaria lineal de primer orden.

**Solución general**

\\[
v(t)={sp.latex(funcion)}
\\]

**Velocidad límite**

\\[
\\lim_{{t\\to\\infty}}v(t)={sp.latex(velocidad_limite)}
\\]

La velocidad límite aparece porque el término exponencial tiende a cero cuando el tiempo crece.
"""
    return ResultadoSolucion(
        tipo_ejercicio=TipoEjercicio.CAIDA_RESISTENCIA_AIRE.value,
        texto_analizado=texto,
        desarrollo_markdown=desarrollo,
        parametros_detectados={"velocidad_limite": velocidad_limite},
    )


def resolver_intensidad_luz(texto: str) -> ResultadoSolucion:
    numeros = extraer_numeros(texto)
    advertencias: list[str] = []

    distancia_referencia = _obtener_numero(numeros, 0, 5, advertencias, "distancia de referencia")
    porcentaje_referencia = _obtener_numero(numeros, 1, 70, advertencias, "porcentaje de referencia")
    distancia_consulta = _obtener_numero(numeros, 2, 10, advertencias, "distancia solicitada")

    x = sp.symbols("x", real=True)
    I0 = sp.symbols("I_0", positive=True)
    proporcion = sp.Rational(str(porcentaje_referencia)) / 100
    k = sp.log(proporcion) / sp.Rational(str(distancia_referencia))
    funcion = I0 * sp.exp(k * x)
    valor = sp.simplify(funcion.subs(x, distancia_consulta))

    desarrollo = f"""
### Intensidad de luz

**Modelo diferencial**

\\[
\\frac{{dI}}{{dx}}=kI, \\quad k<0
\\]

**Solución general**

\\[
I(x)=I_0e^{{kx}}
\\]

Dato:

\\[
I({formatear_numero(distancia_referencia)})={sp.N(proporcion, 6)}I_0
\\]

Entonces:

\\[
k=\\frac{{\\ln({sp.N(proporcion, 6)})}}{{{formatear_numero(distancia_referencia)}}}
\\]

\\[
k\\approx {sp.N(k, 6)}
\\]

**Función particular**

\\[
I(x)={sp.latex(sp.simplify(funcion))}
\\]

**Resultado solicitado**

\\[
I({formatear_numero(distancia_consulta)})={sp.latex(valor)}
\\]

\\[
I({formatear_numero(distancia_consulta)})\\approx {sp.N(valor / I0, 6)}I_0
\\]
"""
    return ResultadoSolucion(
        tipo_ejercicio=TipoEjercicio.INTENSIDAD_LUZ.value,
        texto_analizado=texto,
        desarrollo_markdown=desarrollo,
        parametros_detectados={
            "distancia_referencia": distancia_referencia,
            "porcentaje_referencia": porcentaje_referencia,
            "distancia_consulta": distancia_consulta,
            "k": sp.N(k, 8),
        },
        advertencias=advertencias,
    )


def resolver_carbono_14(texto: str) -> ResultadoSolucion:
    texto_normalizado = normalizar_texto(texto)
    numeros = extraer_numeros(texto)
    advertencias: list[str] = []

    vida_media = buscar_numero_por_patron(texto_normalizado, r"vida\s+media\s+(?:de\s+)?([-+]?\d+(?:\.\d+)?)")
    if vida_media is None:
        vida_media = 5730

    porcentaje_detectado = buscar_numero_por_patron(texto_normalizado, r"(\d+(?:\.\d+)?)\s*%")
    fraccion_detectada = None

    if porcentaje_detectado is not None:
        fraccion_detectada = sp.Rational(str(porcentaje_detectado)) / 100
    else:
        patron_fraccion = re.search(r"(\d+(?:\.\d+)?)\s*/\s*(\d+(?:\.\d+)?)", texto_normalizado)
        if patron_fraccion:
            numerador = sp.Rational(patron_fraccion.group(1))
            denominador = sp.Rational(patron_fraccion.group(2))
            if denominador != 0:
                fraccion_detectada = numerador / denominador

    t = sp.symbols("t", real=True)
    T = sp.symbols("T", positive=True)
    y0 = sp.symbols("y_0", positive=True)

    constante = sp.log(2) / T
    funcion_general = y0 * sp.exp(-constante * t)
    funcion_carbono = sp.simplify(funcion_general.subs(T, vida_media))

    edad = None
    bloque_edad = ""
    if fraccion_detectada is not None and fraccion_detectada > 0:
        edad = -sp.Rational(str(vida_media)) * sp.log(fraccion_detectada) / sp.log(2)
        bloque_edad = f"""

**Edad estimada si queda una fracción \\(f={sp.latex(fraccion_detectada)}\\)**

\\[
t=-{formatear_numero(vida_media)}\\frac{{\\ln(f)}}{{\\ln(2)}}
\\]

\\[
t\\approx {sp.N(edad, 6)}\\text{{ años}}
\\]
"""
    else:
        advertencias.append("No detecté porcentaje o fracción restante; se entregó el modelo general.")

    desarrollo = f"""
### Modelo de Carbono 14

**Modelo diferencial**

\\[
\\frac{{dy}}{{dt}}=-Ky
\\]

**Solución general**

\\[
y(t)=y_0e^{{-Kt}}
\\]

La vida media significa que cuando \\(t=T\\), queda la mitad:

\\[
y(T)=\\frac{{y_0}}{{2}}
\\]

Sustituyendo:

\\[
\\frac{{y_0}}{{2}}=y_0e^{{-KT}}
\\]

\\[
\\frac{{1}}{{2}}=e^{{-KT}}
\\]

Aplicando logaritmo natural:

\\[
\\ln\\left(\\frac{{1}}{{2}}\\right)=-KT
\\]

Por tanto:

\\[
K=\\frac{{\\ln(2)}}{{T}}
\\]

**Función general con vida media**

\\[
y(t)=y_0e^{{-\\frac{{\\ln(2)}}{{T}}t}}
\\]

**Usando \\(T={formatear_numero(vida_media)}\\) años**

\\[
y(t)={sp.latex(funcion_carbono)}
\\]

Forma equivalente:

\\[
y(t)=y_0\\cdot 2^{{-t/{formatear_numero(vida_media)}}}
\\]
{bloque_edad}
"""
    parametros = {
        "vida_media": vida_media,
        "K": sp.N(sp.log(2) / vida_media, 8),
    }
    if fraccion_detectada is not None:
        parametros["fraccion_restante"] = fraccion_detectada
    if edad is not None:
        parametros["edad_estimada"] = sp.N(edad, 8)

    return ResultadoSolucion(
        tipo_ejercicio=TipoEjercicio.CARBONO_14.value,
        texto_analizado=texto,
        desarrollo_markdown=desarrollo,
        parametros_detectados=parametros,
        advertencias=advertencias,
    )


def _obtener_numero(
    numeros: list[float],
    indice: int,
    valor_por_defecto: float,
    advertencias: list[str],
    nombre: str,
) -> float:
    if indice < len(numeros):
        return numeros[indice]
    advertencias.append(f"No se detectó {nombre}; se usó {valor_por_defecto} como valor por defecto.")
    return valor_por_defecto
