"""Clases base para las entidades del juego."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from math import cos, isfinite, pi, sin, sqrt

import pygame


class EntidadBase(ABC):
    """Estado y actualización por tiempo compartidos por las entidades."""

    VELOCIDAD_CONTROL = 300.0
    TECLAS_IZQUIERDA = (pygame.K_LEFT, pygame.K_a)
    TECLAS_DERECHA = (pygame.K_RIGHT, pygame.K_d)
    TECLAS_ARRIBA = (pygame.K_UP, pygame.K_w)
    TECLAS_ABAJO = (pygame.K_DOWN, pygame.K_s)
    TECLAS_MOVIMIENTO = (
        TECLAS_IZQUIERDA + TECLAS_DERECHA + TECLAS_ARRIBA + TECLAS_ABAJO
    )

    def __init__(
        self,
        x: float,
        y: float,
        ancho: int,
        alto: int,
        vx: float = 0.0,
        vy: float = 0.0,
        g: float = 980.0,
    ) -> None:
        if ancho <= 0 or alto <= 0:
            raise ValueError("El ancho y el alto de la entidad deben ser positivos.")
        if not isfinite(g):
            raise ValueError("g debe ser un número finito.")

        self.x = float(x)
        self.y = float(y)
        self.vx = float(vx)
        self.vy = float(vy)
        self.g = float(g)
        self.hitbox = pygame.Rect(round(self.x), round(self.y), ancho, alto)
        self._teclas_pulsadas: dict[int, int] = {}
        self._contador_pulsaciones = 0

    def procesar_eventos(self, eventos: Iterable[pygame.event.Event]) -> None:
        """Guarda el estado y orden de pulsación de las teclas direccionales."""
        for evento in eventos:
            if evento.type == pygame.KEYDOWN and evento.key in self.TECLAS_MOVIMIENTO:
                if evento.key not in self._teclas_pulsadas:
                    self._contador_pulsaciones += 1
                    self._teclas_pulsadas[evento.key] = self._contador_pulsaciones
            elif evento.type == pygame.KEYUP and evento.key in self.TECLAS_MOVIMIENTO:
                self._teclas_pulsadas.pop(evento.key, None)

    def _direccion_eje(
        self,
        teclas_negativas: tuple[int, ...],
        teclas_positivas: tuple[int, ...],
    ) -> int:
        """Elige la dirección de la tecla activa pulsada más recientemente."""
        teclas_activas = tuple(
            tecla
            for tecla in teclas_negativas + teclas_positivas
            if tecla in self._teclas_pulsadas
        )
        if not teclas_activas:
            return 0

        tecla_mas_reciente = max(
            teclas_activas,
            key=self._teclas_pulsadas.__getitem__,
        )
        return -1 if tecla_mas_reciente in teclas_negativas else 1

    @abstractmethod
    def actualizar(
        self,
        dt: float,
        solidos: Iterable[pygame.Rect] = (),
        limites: pygame.Rect | None = None,
    ) -> None:
        """Integra gravedad y movimiento; las subclases deben llamar a super()."""
        if not isfinite(dt) or dt < 0:
            raise ValueError("dt debe ser un número finito mayor o igual a cero.")

        self.vx = (
            self._direccion_eje(self.TECLAS_IZQUIERDA, self.TECLAS_DERECHA)
            * self.VELOCIDAD_CONTROL
        )

        teclas_verticales = self.TECLAS_ARRIBA + self.TECLAS_ABAJO
        if any(tecla in self._teclas_pulsadas for tecla in teclas_verticales):
            self.vy = (
                self._direccion_eje(self.TECLAS_ARRIBA, self.TECLAS_ABAJO)
                * self.VELOCIDAD_CONTROL
            )

        self.vy += self.g * dt
        self.resolver_colisiones_aabb(dt, solidos, limites)

    def resolver_colisiones_aabb(
        self,
        dt: float,
        solidos: Iterable[pygame.Rect],
        limites: pygame.Rect | None = None,
    ) -> None:
        """Mueve y resuelve las colisiones AABB por separado en X y luego en Y."""
        if not isfinite(dt) or dt < 0:
            raise ValueError("dt debe ser un número finito mayor o igual a cero.")

        rectangulos_solidos = tuple(
            solido for solido in solidos if solido.width > 0 and solido.height > 0
        )
        self._mover_horizontal(self.vx * dt, rectangulos_solidos, limites)
        self._sincronizar_hitbox()
        self._mover_vertical(self.vy * dt, rectangulos_solidos, limites)
        self._sincronizar_hitbox()

    def _mover_horizontal(
        self,
        desplazamiento: float,
        solidos: tuple[pygame.Rect, ...],
        limites: pygame.Rect | None,
    ) -> None:
        destino_x = self.x + desplazamiento
        hubo_colision = False

        if limites is not None:
            x_minimo = limites.left
            x_maximo = max(x_minimo, limites.right - self.hitbox.width)
            destino_limitado = max(x_minimo, min(destino_x, x_maximo))
            hubo_colision = destino_limitado != destino_x
            destino_x = destino_limitado

        if desplazamiento > 0:
            for solido in solidos:
                if (
                    self._solapa_vertical(solido)
                    and self.x + self.hitbox.width <= solido.left
                    and destino_x + self.hitbox.width > solido.left
                ):
                    destino_x = min(destino_x, solido.left - self.hitbox.width)
                    hubo_colision = True
        elif desplazamiento < 0:
            for solido in solidos:
                if (
                    self._solapa_vertical(solido)
                    and self.x >= solido.right
                    and destino_x < solido.right
                ):
                    destino_x = max(destino_x, solido.right)
                    hubo_colision = True

        self.x = destino_x
        if hubo_colision:
            self.vx = 0.0

    def _mover_vertical(
        self,
        desplazamiento: float,
        solidos: tuple[pygame.Rect, ...],
        limites: pygame.Rect | None,
    ) -> None:
        destino_y = self.y + desplazamiento
        hubo_colision = False

        if limites is not None:
            y_minimo = limites.top
            y_maximo = max(y_minimo, limites.bottom - self.hitbox.height)
            destino_limitado = max(y_minimo, min(destino_y, y_maximo))
            hubo_colision = destino_limitado != destino_y
            destino_y = destino_limitado

        if desplazamiento > 0:
            for solido in solidos:
                if (
                    self._solapa_horizontal(solido)
                    and self.y + self.hitbox.height <= solido.top
                    and destino_y + self.hitbox.height > solido.top
                ):
                    destino_y = min(destino_y, solido.top - self.hitbox.height)
                    hubo_colision = True
        elif desplazamiento < 0:
            for solido in solidos:
                if (
                    self._solapa_horizontal(solido)
                    and self.y >= solido.bottom
                    and destino_y < solido.bottom
                ):
                    destino_y = max(destino_y, solido.bottom)
                    hubo_colision = True

        self.y = destino_y
        if hubo_colision:
            self.vy = 0.0

    def _sincronizar_hitbox(self) -> None:
        self.hitbox.topleft = (round(self.x), round(self.y))

    def _solapa_horizontal(self, solido: pygame.Rect) -> bool:
        return self.x < solido.right and self.x + self.hitbox.width > solido.left

    def _solapa_vertical(self, solido: pygame.Rect) -> bool:
        return self.y < solido.bottom and self.y + self.hitbox.height > solido.top


class Planta:
    """Estado educativo de una planta que necesita agua."""

    def __init__(self, necesita_agua: bool = True) -> None:
        self.necesita_agua = necesita_agua
        self.marchita = False

    def regar(self) -> bool:
        """Riega o recupera la planta y devuelve si cambió su estado."""
        if not self.necesita_agua and not self.marchita:
            return False

        self.necesita_agua = False
        self.marchita = False
        return True

    def comer(self) -> None:
        """Marca la planta como marchita después de que una plaga la alcance."""
        self.necesita_agua = True
        self.marchita = True


ObjetivoEnemigo = tuple[int, tuple[int, int]]


@dataclass(frozen=True)
class _ContextoEnemigo:
    hitbox_jugador: pygame.Rect
    objetivos: Sequence[ObjetivoEnemigo]


def calcular_distancia_euclidiana(
    hitbox_enemigo: pygame.Rect,
    hitbox_jugador: pygame.Rect,
) -> float:
    """Calcula la distancia entre los centros de dos hitboxes."""
    x1, y1 = hitbox_enemigo.center
    x2, y2 = hitbox_jugador.center
    return sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)


ComportamientoEnemigo = Callable[
    [float, _ContextoEnemigo],
    int | None,
]


class Enemigo:
    """Enemigo con estados de patrulla, persecución y ataque."""

    PATRULLA = "PATRULLA"
    PERSECUCION = "PERSECUCION"
    ATAQUE = "ATAQUE"
    DISTANCIA_PERSECUCION = 300.0
    DISTANCIA_ATAQUE = 50.0
    DURACION_COOLDOWN_ATAQUE = 2.0
    EPSILON_COOLDOWN = 1e-9
    ANCHO_HITBOX = 28
    ALTO_HITBOX = 28
    ANCHO_ATTACKBOX = 44
    ALTO_ATTACKBOX = 44
    RADIO_MORDIDA = 17.0
    RADIO_PATRULLA_X = 20.0
    RADIO_PATRULLA_Y = 12.0

    def __init__(self, x: float, y: float, velocidad: float = 42.0) -> None:
        if not isfinite(velocidad) or velocidad <= 0:
            raise ValueError("La velocidad del enemigo debe ser positiva y finita.")

        self.posicion = pygame.Vector2(x, y)
        self.velocidad = velocidad
        self.hitbox = pygame.Rect(0, 0, self.ANCHO_HITBOX, self.ALTO_HITBOX)
        self._sincronizar_hitbox()
        self.objetivo: int | None = None
        self.animacion = 0.0
        self.cooldown_ataque = 0.0
        self.attackbox_enemigo: pygame.Rect | None = None
        self.estado = self.PATRULLA
        self._centro_patrulla = self.posicion.copy()
        self.comportamientos: dict[str, ComportamientoEnemigo] = {
            self.PATRULLA: self._patrullar,
            self.PERSECUCION: self._perseguir,
            self.ATAQUE: self._atacar,
        }

    def actualizar(
        self,
        dt: float,
        hitbox_jugador: pygame.Rect,
        objetivos: Sequence[ObjetivoEnemigo] = (),
    ) -> int | None:
        """Ejecuta el comportamiento asociado al estado actual."""
        if not isfinite(dt) or dt < 0:
            raise ValueError("dt debe ser un número finito mayor o igual a cero.")

        self.cooldown_ataque = max(0.0, self.cooldown_ataque - dt)
        if self.cooldown_ataque <= self.EPSILON_COOLDOWN:
            self.cooldown_ataque = 0.0
        self.attackbox_enemigo = None
        comportamiento = self.comportamientos.get(self.estado)
        if comportamiento is None:
            raise ValueError(f"Estado de enemigo desconocido: {self.estado!r}.")
        contexto = _ContextoEnemigo(hitbox_jugador, objetivos)
        return comportamiento(dt, contexto)

    def _sincronizar_hitbox(self) -> None:
        self.hitbox.center = (round(self.posicion.x), round(self.posicion.y))

    def _patrullar(
        self,
        dt: float,
        contexto: _ContextoEnemigo,
    ) -> int | None:
        distancia = calcular_distancia_euclidiana(
            self.hitbox,
            contexto.hitbox_jugador,
        )
        if distancia <= self.DISTANCIA_PERSECUCION:
            self.estado = self.PERSECUCION
            return None

        self.animacion += dt
        self.posicion.x = (
            self._centro_patrulla.x
            + cos(self.animacion) * self.RADIO_PATRULLA_X
        )
        self.posicion.y = (
            self._centro_patrulla.y
            + sin(self.animacion) * self.RADIO_PATRULLA_Y
        )
        self._sincronizar_hitbox()
        return None

    def _perseguir(
        self,
        dt: float,
        contexto: _ContextoEnemigo,
    ) -> int | None:
        distancia_jugador = calcular_distancia_euclidiana(
            self.hitbox,
            contexto.hitbox_jugador,
        )
        if distancia_jugador > self.DISTANCIA_PERSECUCION:
            self.objetivo = None
            self.estado = self.PATRULLA
            return None

        if (
            distancia_jugador <= self.DISTANCIA_ATAQUE
            and self.cooldown_ataque <= 0
        ):
            self.objetivo = None
            self.estado = self.ATAQUE
            return None

        if not contexto.objetivos:
            self.objetivo = None
            return None

        indice, (x, y) = min(
            contexto.objetivos,
            key=lambda objetivo: self.posicion.distance_squared_to(objetivo[1]),
        )
        self.objetivo = indice
        destino = pygame.Vector2(x, y)
        diferencia = destino - self.posicion
        distancia = diferencia.length()
        if distancia <= self.RADIO_MORDIDA:
            if self.cooldown_ataque <= 0:
                self.estado = self.ATAQUE
            return None

        desplazamiento = min(distancia - self.RADIO_MORDIDA, self.velocidad * dt)
        if desplazamiento > 0:
            self.posicion += diferencia * (desplazamiento / distancia)
            self._sincronizar_hitbox()
        self.animacion += dt
        return None

    def _atacar(
        self,
        dt: float,
        contexto: _ContextoEnemigo,
    ) -> int | None:
        self.animacion += dt
        self.attackbox_enemigo = pygame.Rect(
            0,
            0,
            self.ANCHO_ATTACKBOX,
            self.ALTO_ATTACKBOX,
        )
        self.attackbox_enemigo.center = self.hitbox.center
        self.cooldown_ataque = self.DURACION_COOLDOWN_ATAQUE

        self.estado = self.PERSECUCION
        indice_atacado = None
        if self.objetivo is not None:
            objetivo = next(
                (
                    objetivo
                    for objetivo in contexto.objetivos
                    if objetivo[0] == self.objetivo
                ),
                None,
            )
            if (
                objetivo is not None
                and self.attackbox_enemigo.collidepoint(objetivo[1])
            ):
                indice_atacado = objetivo[0]

        self.objetivo = None
        return indice_atacado


class Plaga(Enemigo):
    """Enemigo tipo plaga, conservado para la escena actual."""


class Mariposa:
    """Mariposa decorativa que vuela suavemente dentro de la huerta."""

    DURACION_EN_HUERTA = 8.0
    VELOCIDAD_ANGULAR_SALIDA = 2 * pi
    VELOCIDAD_RADIAL_SALIDA = 22.0
    VELOCIDAD_DERIVA_SALIDA = 180.0
    RADIO_MAXIMO_SALIDA = 38.0
    DURACION_CIRCULO_ANTES_DE_SALIR = 1.0

    def __init__(
        self,
        x: float,
        y: float,
        fase: float = 0.0,
        velocidad: float = 48.0,
    ) -> None:
        if not isfinite(fase):
            raise ValueError("La fase de la mariposa debe ser finita.")
        if not isfinite(velocidad) or velocidad <= 0:
            raise ValueError("La velocidad de la mariposa debe ser positiva y finita.")

        self.posicion = pygame.Vector2(x, y)
        self.fase = fase
        self.velocidad = velocidad
        self.animacion = 0.0
        self.tiempo_en_huerta = 0.0
        self.saliendo = False
        self._direccion_salida = 0
        self._centro_espiral = pygame.Vector2(x, y)
        self._tiempo_salida = 0.0
        self._angulo_salida = fase

    def actualizar(
        self,
        dt: float,
        limites_huerta: pygame.Rect,
        limites_pantalla: pygame.Rect,
    ) -> bool:
        """Vuela ocho segundos en la huerta y luego sale por un lateral."""
        if not isfinite(dt) or dt < 0:
            raise ValueError("dt debe ser un número finito mayor o igual a cero.")

        self.animacion += dt
        if not self.saliendo:
            self.tiempo_en_huerta += dt
            if self.tiempo_en_huerta >= self.DURACION_EN_HUERTA - 1e-9:
                self.tiempo_en_huerta = self.DURACION_EN_HUERTA
                self.saliendo = True
                self._direccion_salida = (
                    -1 if self.posicion.x < limites_huerta.centerx else 1
                )
                self._centro_espiral = self.posicion.copy()

        if self.saliendo:
            self._tiempo_salida += dt
            self._angulo_salida += self.VELOCIDAD_ANGULAR_SALIDA * dt
            radio = min(
                self.RADIO_MAXIMO_SALIDA,
                self.VELOCIDAD_RADIAL_SALIDA * self._tiempo_salida,
            )
            tiempo_hacia_borde = max(
                0.0,
                self._tiempo_salida - self.DURACION_CIRCULO_ANTES_DE_SALIR,
            )
            self.posicion.x = (
                self._centro_espiral.x
                + self._direccion_salida
                * self.VELOCIDAD_DERIVA_SALIDA
                * tiempo_hacia_borde
                + cos(self._angulo_salida) * radio
            )
            posicion_y = (
                self._centro_espiral.y + sin(self._angulo_salida) * radio
            )
            margen_vertical = min(radio, limites_pantalla.height / 2)
            self.posicion.y = max(
                limites_pantalla.top + margen_vertical,
                min(posicion_y, limites_pantalla.bottom - margen_vertical),
            )
            return (
                limites_pantalla.left
                <= self.posicion.x
                <= limites_pantalla.right
                and limites_pantalla.top
                <= self.posicion.y
                <= limites_pantalla.bottom
            )

        direccion = pygame.Vector2(
            cos(self.animacion * 0.9 + self.fase),
            sin(self.animacion * 1.3 + self.fase) * 0.65,
        )
        self.posicion += direccion * self.velocidad * dt

        if self.posicion.x < limites_huerta.left or self.posicion.x > limites_huerta.right:
            self.posicion.x = max(
                limites_huerta.left,
                min(self.posicion.x, limites_huerta.right),
            )
            self.fase = pi - self.fase
        if self.posicion.y < limites_huerta.top or self.posicion.y > limites_huerta.bottom:
            self.posicion.y = max(
                limites_huerta.top,
                min(self.posicion.y, limites_huerta.bottom),
            )
            self.fase = -self.fase
        return True


class Pajaro:
    """Ave que merodea y se aleja del area protegida por el espantapajaros."""

    def __init__(
        self,
        x: float,
        y: float,
        fase: float = 0.0,
        velocidad: float = 68.0,
    ) -> None:
        if not isfinite(fase):
            raise ValueError("La fase del pajaro debe ser finita.")
        if not isfinite(velocidad) or velocidad <= 0:
            raise ValueError("La velocidad del pajaro debe ser positiva y finita.")

        self.posicion = pygame.Vector2(x, y)
        self.fase = fase
        self.velocidad = velocidad
        self.animacion = 0.0

    def actualizar(
        self,
        dt: float,
        limites: pygame.Rect,
        zona_protegida: pygame.Rect,
        espantapajaros: tuple[int, int],
    ) -> None:
        """Vuela alrededor del jardin y evita entrar en los cultivos protegidos."""
        if not isfinite(dt) or dt < 0:
            raise ValueError("dt debe ser un número finito mayor o igual a cero.")

        self.animacion += dt
        if zona_protegida.collidepoint(self.posicion):
            distancias_borde = (
                (self.posicion.x - zona_protegida.left, pygame.Vector2(-1, 0)),
                (zona_protegida.right - self.posicion.x, pygame.Vector2(1, 0)),
                (self.posicion.y - zona_protegida.top, pygame.Vector2(0, -1)),
                (zona_protegida.bottom - self.posicion.y, pygame.Vector2(0, 1)),
            )
            direccion = min(distancias_borde, key=lambda borde: borde[0])[1]
            repulsion = self.posicion - pygame.Vector2(espantapajaros)
            if repulsion.length_squared() > 0:
                direccion += repulsion.normalize() * 0.15
            direccion.normalize_ip()
        else:
            direccion = pygame.Vector2(
                cos(self.animacion * 0.55 + self.fase),
                sin(self.animacion * 0.8 + self.fase) * 0.45,
            ).normalize()

        self.posicion += direccion * self.velocidad * dt
        if self.posicion.x < limites.left or self.posicion.x > limites.right:
            self.posicion.x = max(limites.left, min(self.posicion.x, limites.right))
            self.fase = pi - self.fase
        if self.posicion.y < limites.top or self.posicion.y > limites.bottom:
            self.posicion.y = max(limites.top, min(self.posicion.y, limites.bottom))
            self.fase = -self.fase
