from dataclasses import dataclass, field


@dataclass
class ResultadoSolucion:
    tipo_ejercicio: str
    texto_analizado: str
    desarrollo_markdown: str
    parametros_detectados: dict[str, object] = field(default_factory=dict)
    advertencias: list[str] = field(default_factory=list)

    def exportar_como_texto(self) -> str:
        lineas = [
            "SOLUCIÓN DE ECUACIÓN DIFERENCIAL",
            "=" * 40,
            f"Tipo detectado: {self.tipo_ejercicio}",
            "",
            "TEXTO ANALIZADO:",
            self.texto_analizado,
            "",
            "PARÁMETROS DETECTADOS:",
        ]

        if self.parametros_detectados:
            for clave, valor in self.parametros_detectados.items():
                lineas.append(f"- {clave}: {valor}")
        else:
            lineas.append("- No se detectaron parámetros numéricos.")

        if self.advertencias:
            lineas.extend(["", "ADVERTENCIAS:"])
            for advertencia in self.advertencias:
                lineas.append(f"- {advertencia}")

        lineas.extend(["", "DESARROLLO:", self.desarrollo_markdown])
        return "\n".join(lineas)
