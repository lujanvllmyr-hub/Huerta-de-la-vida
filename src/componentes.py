"""Componentes reutilizables que se pueden componer con entidades del juego."""

from math import isfinite


class ComponenteSalud:
    """Gestiona la salud de una entidad mediante composición."""

    def __init__(self, salud_maxima: float) -> None:
        self._salud_maxima = self._validar_valor(salud_maxima, "salud_maxima")
        if self._salud_maxima == 0:
            raise ValueError("salud_maxima debe ser mayor que cero.")

        # El estado privado evita cambios que eludan las reglas de salud.
        self._salud = self._salud_maxima

    @property
    def salud_maxima(self) -> float:
        return self._salud_maxima

    @property
    def salud(self) -> float:
        return self._salud

    @property
    def esta_vivo(self) -> bool:
        return self._salud > 0

    def recibir_dano(self, cantidad: float) -> None:
        cantidad_validada = self._validar_valor(cantidad, "cantidad")
        # El límite inferior mantiene la salud en el intervalo válido [0, máxima].
        self._salud = max(0.0, self._salud - cantidad_validada)

    def curar(self, cantidad: float) -> None:
        cantidad_validada = self._validar_valor(cantidad, "cantidad")
        # El límite superior evita curaciones por encima de la capacidad máxima.
        self._salud = min(self._salud_maxima, self._salud + cantidad_validada)

    @staticmethod
    def _validar_valor(valor: float, nombre: str) -> float:
        if isinstance(valor, bool) or not isinstance(valor, (int, float)):
            raise ValueError(f"{nombre} debe ser un número finito no negativo.")

        try:
            valor_validado = float(valor)
        except OverflowError as error:
            raise ValueError(f"{nombre} debe ser un número finito no negativo.") from error

        if not isfinite(valor_validado) or valor_validado < 0:
            raise ValueError(f"{nombre} debe ser un número finito no negativo.")
        return valor_validado
