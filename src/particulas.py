"""Pool reutilizable de partículas para efectos visuales del juego."""

from __future__ import annotations

from dataclasses import dataclass
from math import cos, isfinite, pi, sin
from random import choice, randint, uniform

import pygame

MAX_PARTICULAS = 100
DURACION_MINIMA = 0.55
DURACION_MAXIMA = 0.9
GRAVEDAD = 150.0
COLORES_PARTICULAS = (
    (75, 181, 91),
    (141, 211, 100),
    (226, 218, 112),
)


@dataclass(slots=True)
class _Particula:
    """Estado reutilizable de una partícula individual."""

    x: float = 0.0
    y: float = 0.0
    velocidad_x: float = 0.0
    velocidad_y: float = 0.0
    tiempo_total: float = 0.0
    tiempo_restante: float = 0.0
    radio: int = 0
    color: tuple[int, int, int] = (255, 255, 255)
    activa: bool = False

    @property
    def alpha(self) -> int:
        if not self.activa or self.tiempo_total <= 0:
            return 0
        return round((self.tiempo_restante / self.tiempo_total) * 255)

    def activar(self, x: float, y: float) -> None:
        angulo = uniform(0.0, 2 * pi)
        velocidad = uniform(45.0, 135.0)
        self.x = x
        self.y = y
        self.velocidad_x = cos(angulo) * velocidad
        self.velocidad_y = sin(angulo) * velocidad - 35.0
        self.tiempo_total = uniform(DURACION_MINIMA, DURACION_MAXIMA)
        self.tiempo_restante = self.tiempo_total
        self.radio = randint(2, 4)
        self.color = choice(COLORES_PARTICULAS)
        self.activa = True

    def actualizar(self, dt: float) -> None:
        if not self.activa:
            return

        self.tiempo_restante = max(0.0, self.tiempo_restante - dt)
        if self.tiempo_restante == 0:
            self.activa = False
            return

        self.velocidad_y += GRAVEDAD * dt
        self.x += self.velocidad_x * dt
        self.y += self.velocidad_y * dt


class EmisorParticulas:
    """Emite partículas desde un pool fijo de cien objetos reutilizables."""

    def __init__(self) -> None:
        self._particulas = [_Particula() for _ in range(MAX_PARTICULAS)]
        self._superficie: pygame.Surface | None = None

    def emitir(self, x: float, y: float, cantidad: int = 15) -> int:
        """Activa partículas disponibles y devuelve cuántas pudo emitir."""
        if not isfinite(x) or not isfinite(y):
            raise ValueError("La posición de emisión debe ser finita.")
        if isinstance(cantidad, bool) or not isinstance(cantidad, int) or cantidad < 0:
            raise ValueError("La cantidad de partículas debe ser un entero no negativo.")
        if cantidad == 0:
            return 0

        emitidas = 0
        for particula in self._particulas:
            if particula.activa:
                continue
            particula.activar(x, y)
            emitidas += 1
            if emitidas == cantidad:
                break
        return emitidas

    def actualizar(self, dt: float) -> None:
        """Avanza las partículas activas y las devuelve al pool al expirar."""
        if not isfinite(dt) or dt < 0:
            raise ValueError("dt debe ser un número finito mayor o igual a cero.")

        for particula in self._particulas:
            particula.actualizar(dt)

    def dibujar(self, pantalla: pygame.Surface) -> None:
        """Dibuja las partículas activas con su transparencia actual."""
        if not any(particula.activa for particula in self._particulas):
            return

        if self._superficie is None or self._superficie.get_size() != pantalla.get_size():
            self._superficie = pygame.Surface(pantalla.get_size(), pygame.SRCALPHA)
        self._superficie.fill((0, 0, 0, 0))

        for particula in self._particulas:
            if not particula.activa:
                continue
            pygame.draw.circle(
                self._superficie,
                (*particula.color, particula.alpha),
                (round(particula.x), round(particula.y)),
                particula.radio,
            )

        pantalla.blit(self._superficie, (0, 0))

    def limpiar(self) -> None:
        """Desactiva todas las partículas sin destruir los objetos del pool."""
        for particula in self._particulas:
            particula.activa = False
