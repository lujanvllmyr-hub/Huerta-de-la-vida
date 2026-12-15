"""Reproducción de música de fondo y efectos de sonido del juego."""

from __future__ import annotations

from pathlib import Path

import pygame

if __package__:
    from .recursos import ruta_recurso
else:
    from recursos import ruta_recurso


CARPETA_AUDIO = ruta_recurso("audio")
MUSICA_HUERTA = CARPETA_AUDIO / "musica_huerta.wav"
MUSICA_FINAL = CARPETA_AUDIO / "musica_final.wav"
EFECTO_RIEGO = CARPETA_AUDIO / "regar_planta.wav"
EFECTO_INSECTOS = CARPETA_AUDIO / "insectos.wav"
EFECTO_PAJAROS = CARPETA_AUDIO / "pajaros.wav"
EFECTO_LLUVIA = CARPETA_AUDIO / "lluvia_final.wav"
EFECTO_TRUENOS = CARPETA_AUDIO / "truenos.wav"
RUTAS_EFECTOS = (
    EFECTO_RIEGO,
    EFECTO_INSECTOS,
    EFECTO_PAJAROS,
    EFECTO_LLUVIA,
    EFECTO_TRUENOS,
)


class GestorAudio:
    """Controla la música en bucle y los efectos que pueden superponerse."""

    def __init__(self) -> None:
        if pygame.mixer.get_init() is None:
            pygame.mixer.init()
        if pygame.mixer.get_num_channels() < 16:
            pygame.mixer.set_num_channels(16)
        self._efectos: dict[Path, pygame.mixer.Sound] = {
            ruta: pygame.mixer.Sound(str(self._resolver_ruta(ruta)))
            for ruta in RUTAS_EFECTOS
        }

    def reproducir_musica(self, ruta_archivo: str | Path) -> None:
        """Reproduce una pista de fondo en bucle continuo."""
        ruta = self._resolver_ruta(ruta_archivo)
        pygame.mixer.music.load(str(ruta))
        pygame.mixer.music.play(loops=-1)

    def reproducir_efecto(self, ruta_archivo: str | Path) -> None:
        """Reproduce un efecto corto sin interrumpir otros sonidos."""
        ruta = self._normalizar_ruta(ruta_archivo)
        efecto = self._efectos.get(ruta)
        if efecto is None:
            ruta_resuelta = self._resolver_ruta(ruta_archivo)
            efecto = pygame.mixer.Sound(str(ruta_resuelta))
            self._efectos[ruta] = efecto
        efecto.play()

    def pausar(self) -> None:
        """Pausa la música y los efectos activos."""
        pygame.mixer.music.pause()
        pygame.mixer.pause()

    def reanudar(self) -> None:
        """Reanuda la música y los efectos pausados."""
        pygame.mixer.music.unpause()
        pygame.mixer.unpause()

    @staticmethod
    def _normalizar_ruta(ruta_archivo: str | Path) -> Path:
        ruta = Path(ruta_archivo)
        if not ruta.is_absolute():
            return CARPETA_AUDIO / ruta
        return ruta

    @staticmethod
    def _resolver_ruta(ruta_archivo: str | Path) -> Path:
        ruta = Path(ruta_archivo)
        if not ruta.is_absolute():
            ruta_audio = CARPETA_AUDIO / ruta
            ruta = ruta_audio if ruta_audio.is_file() else ruta
        ruta = ruta.resolve()
        if not ruta.is_file():
            raise FileNotFoundError(f"No se encontró el archivo de audio: {ruta}")
        return ruta
