"""Lógica de colisiones de ataque y daño entre entidades."""

from collections.abc import Iterable
from math import isfinite

import pygame

if __package__:
    from .componentes import ComponenteSalud
else:
    from componentes import ComponenteSalud

DURACION_INVULNERABILIDAD = 1.0


def comprobar_colision_ataque(
    attackboxes: Iterable[pygame.Rect],
    hurtbox: pygame.Rect,
    salud: ComponenteSalud,
    cantidad_dano: float,
    dt: float,
    temporizador_invulnerabilidad: float,
) -> tuple[bool, float]:
    """Aplica daño por colisión y devuelve si impactó y el tiempo restante."""
    if not isfinite(dt) or dt < 0:
        raise ValueError("dt debe ser un número finito mayor o igual a cero.")
    if not isfinite(temporizador_invulnerabilidad) or temporizador_invulnerabilidad < 0:
        raise ValueError(
            "El temporizador de invulnerabilidad debe ser un número finito "
            "mayor o igual a cero."
        )

    # dt representa los segundos transcurridos; el temporizador avanza una vez por actualización.
    tiempo_restante = max(0.0, temporizador_invulnerabilidad - dt)
    if tiempo_restante > 0:
        return False, tiempo_restante

    # Un solo impacto por actualización evita acumular daño de varias cajas simultáneas.
    if any(attackbox.colliderect(hurtbox) for attackbox in attackboxes):
        salud.recibir_dano(cantidad_dano)
        return True, DURACION_INVULNERABILIDAD

    return False, tiempo_restante
