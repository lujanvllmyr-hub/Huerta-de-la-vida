"""Escenas del menú y del primer nivel de Huerta de la Vida."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from math import isfinite, sin

import pygame

if __package__:
    from .entidades import EntidadBase, Mariposa, Pajaro, Planta, Plaga
    from .gestor_escenas import EscenaBase, GestorEscenas
    from .gestor_audio import (
        EFECTO_INSECTOS,
        EFECTO_LLUVIA,
        EFECTO_PAJAROS,
        EFECTO_RIEGO,
        EFECTO_TRUENOS,
        MUSICA_FINAL,
        MUSICA_HUERTA,
        GestorAudio,
    )
    from .particulas import EmisorParticulas
else:
    from entidades import EntidadBase, Mariposa, Pajaro, Planta, Plaga
    from gestor_escenas import EscenaBase, GestorEscenas
    from gestor_audio import (
        EFECTO_INSECTOS,
        EFECTO_LLUVIA,
        EFECTO_PAJAROS,
        EFECTO_RIEGO,
        EFECTO_TRUENOS,
        MUSICA_FINAL,
        MUSICA_HUERTA,
        GestorAudio,
    )
    from particulas import EmisorParticulas

ESTADO_MENU = "menu"
ESTADO_NIVEL_1 = "nivel_1"

VERDE_OSCURO = (36, 74, 47)
TEXTO_INSTRUCCION_JABON = "F: usa jabón para convertir plagas en mariposas"


def _dibujar_flor(
    pantalla: pygame.Surface,
    x: int,
    base_y: int,
    escala: float,
    color: tuple[int, int, int],
) -> None:
    centro_y = base_y - round(14 * escala)
    pygame.draw.line(
        pantalla,
        (49, 126, 62),
        (x, centro_y + round(5 * escala)),
        (x, base_y + round(10 * escala)),
        max(1, round(2 * escala)),
    )
    for dx, dy in ((0, -5), (5, 0), (0, 5), (-5, 0)):
        pygame.draw.circle(
            pantalla,
            color,
            (x + round(dx * escala), centro_y + round(dy * escala)),
            max(2, round(4 * escala)),
        )
    pygame.draw.circle(
        pantalla,
        (255, 239, 157),
        (x, centro_y),
        max(2, round(2 * escala)),
    )


class EscenaMenu(EscenaBase):
    """Portada ilustrada con botón de inicio e instrucciones sencillas."""

    TECLAS_COMENZAR = (pygame.K_RETURN, pygame.K_KP_ENTER)

    def __init__(self, al_comenzar: Callable[[], None]) -> None:
        self._al_comenzar = al_comenzar
        self._fuente_titulo = pygame.font.Font(None, 68)
        self._fuente_subtitulo = pygame.font.Font(None, 28)
        self._fuente_titulo_instrucciones = pygame.font.Font(None, 27)
        self._fuente_instrucciones = pygame.font.Font(None, 22)
        self._ancho = 960
        self._alto = 540
        self._boton_iniciar = pygame.Rect(355, 367, 250, 65)
        self._tiempo_animacion = 0.0

    def procesar_eventos(self, eventos: Iterable[pygame.event.Event]) -> None:
        for evento in eventos:
            if evento.type == pygame.KEYDOWN and evento.key in self.TECLAS_COMENZAR:
                self._al_comenzar()
                return
            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                if self._boton_iniciar.collidepoint(evento.pos):
                    self._al_comenzar()
                    return

    def actualizar(self, dt: float) -> None:
        self._tiempo_animacion += dt

    def dibujar(self, pantalla: pygame.Surface) -> None:
        self._ancho, self._alto = pantalla.get_size()
        pantalla.fill((142, 211, 224))
        pygame.draw.rect(pantalla, (115, 184, 99), (0, self._alto * 0.59, self._ancho, self._alto))
        self._dibujar_follaje(pantalla)
        self._dibujar_espantapajaros(pantalla)
        self._dibujar_flores(pantalla)

        self._dibujar_titulo(pantalla)
        subtitulo = self._fuente_subtitulo.render(
            "¡Cada pequeño cuidado hace crecer un gran jardín!", True, VERDE_OSCURO
        )
        pantalla.blit(subtitulo, subtitulo.get_rect(center=(self._ancho // 2, int(self._alto * 0.25))))
        self._dibujar_instrucciones(pantalla)

        boton = self._boton_iniciar = pygame.Rect(
            int(self._ancho * 0.37),
            int(self._alto * 0.69),
            int(self._ancho * 0.26),
            int(self._alto * 0.12),
        )
        pygame.draw.rect(pantalla, (37, 112, 68), boton.move(0, 5), border_radius=16)
        pygame.draw.rect(pantalla, (75, 181, 91), boton, border_radius=16)
        pygame.draw.rect(pantalla, (197, 241, 131), boton, 4, border_radius=16)
        iniciar = self._fuente_subtitulo.render("JUGAR  |  ENTER", True, (255, 255, 226))
        pantalla.blit(iniciar, iniciar.get_rect(center=boton.center))

    def _dibujar_titulo(self, pantalla: pygame.Surface) -> None:
        escala = self._alto / 540
        desplazamiento_y = round(sin(self._tiempo_animacion * 2.4) * 4 * escala)
        titulo_izquierdo = self._fuente_titulo.render("HUERTA", True, (43, 151, 77))
        titulo_derecho = self._fuente_titulo.render(" DE LA VIDA", True, (239, 133, 48))
        ancho_titulo = titulo_izquierdo.get_width() + titulo_derecho.get_width()
        inicio_x = (self._ancho - ancho_titulo) // 2
        centro_y = int(self._alto * 0.15) + desplazamiento_y

        sombra_izquierda = self._fuente_titulo.render("HUERTA", True, (58, 103, 56))
        sombra_derecha = self._fuente_titulo.render(" DE LA VIDA", True, (58, 103, 56))
        pantalla.blit(sombra_izquierda, (inicio_x + 2, centro_y - titulo_izquierdo.get_height() // 2 + 3))
        pantalla.blit(
            sombra_derecha,
            (inicio_x + titulo_izquierdo.get_width() + 2, centro_y - titulo_derecho.get_height() // 2 + 3),
        )
        pantalla.blit(
            titulo_izquierdo,
            (inicio_x, centro_y - titulo_izquierdo.get_height() // 2),
        )
        pantalla.blit(
            titulo_derecho,
            (inicio_x + titulo_izquierdo.get_width(), centro_y - titulo_derecho.get_height() // 2),
        )

    def _dibujar_instrucciones(self, pantalla: pygame.Surface) -> None:
        ancho_panel = min(round(self._ancho * 0.76), 720)
        alto_panel = round(self._alto * 0.30)
        panel = pygame.Rect(
            (self._ancho - ancho_panel) // 2,
            round(self._alto * 0.31),
            ancho_panel,
            alto_panel,
        )
        pygame.draw.rect(pantalla, (47, 94, 58), panel.move(0, 5), border_radius=18)
        pygame.draw.rect(pantalla, (255, 248, 218), panel, border_radius=18)
        pygame.draw.rect(pantalla, (244, 173, 73), panel, 4, border_radius=18)

        encabezado = self._fuente_titulo_instrucciones.render(
            "¿CÓMO JUGAR?", True, (39, 130, 73)
        )
        pantalla.blit(encabezado, encabezado.get_rect(midtop=(panel.centerx, panel.y + 10)))
        lineas = (
            "WASD / flechas: moverte     E: regar o recuperar plantas",
            TEXTO_INSTRUCCION_JABON,
        )
        for indice, linea in enumerate(lineas):
            texto = self._fuente_instrucciones.render(linea, True, VERDE_OSCURO)
            pantalla.blit(
                texto,
                texto.get_rect(center=(panel.centerx, panel.y + 57 + indice * 25)),
            )
        objetivo = self._fuente_instrucciones.render(
            "Objetivo: cuida todas las plantas de la huerta.",
            True,
            (177, 91, 39),
        )
        pantalla.blit(
            objetivo,
            objetivo.get_rect(center=(panel.centerx, panel.bottom - 17)),
        )

    def _dibujar_follaje(self, pantalla: pygame.Surface) -> None:
        tamano = max(8, self._alto // 35)
        for columna in range(-1, 13):
            x = columna * (self._ancho // 11)
            color = (69, 151, 77) if columna % 2 else (91, 174, 84)
            pygame.draw.rect(pantalla, color, (x, int(self._alto * 0.91), tamano * 2, tamano))
            pygame.draw.rect(pantalla, (47, 119, 68), (x + tamano, int(self._alto * 0.91) - tamano, tamano, tamano * 2))
        radio_sol = max(
            14,
            self._alto // 16 + round(2 * sin(self._tiempo_animacion * 2)),
        )
        pygame.draw.circle(
            pantalla,
            (255, 225, 112),
            (int(self._ancho * 0.86), int(self._alto * 0.12)),
            radio_sol,
        )

    def _dibujar_espantapajaros(self, pantalla: pygame.Surface) -> None:
        escala = self._alto / 540
        x = round(self._ancho * 0.1)
        base_y = round(self._alto * 0.88)

        def escalar(valor: int) -> int:
            return max(1, round(valor * escala))

        pygame.draw.line(
            pantalla,
            (112, 72, 43),
            (x, base_y - escalar(54)),
            (x, base_y),
            escalar(6),
        )
        pygame.draw.line(
            pantalla,
            (139, 90, 50),
            (x - escalar(25), base_y - escalar(43)),
            (x + escalar(25), base_y - escalar(43)),
            escalar(5),
        )
        pygame.draw.polygon(
            pantalla,
            (227, 128, 57),
            (
                (x - escalar(17), base_y - escalar(45)),
                (x + escalar(17), base_y - escalar(45)),
                (x + escalar(12), base_y - escalar(16)),
                (x, base_y - escalar(10)),
                (x - escalar(12), base_y - escalar(16)),
            ),
        )
        pygame.draw.circle(
            pantalla,
            (238, 190, 126),
            (x, base_y - escalar(61)),
            escalar(11),
        )
        pygame.draw.ellipse(
            pantalla,
            (87, 57, 39),
            (x - escalar(18), base_y - escalar(75), escalar(36), escalar(8)),
        )
        pygame.draw.rect(
            pantalla,
            (112, 72, 43),
            (x - escalar(9), base_y - escalar(83), escalar(18), escalar(10)),
        )

    def _dibujar_flores(self, pantalla: pygame.Surface) -> None:
        escala = self._alto / 540
        base_y = round(self._alto * 0.89)
        flores = (
            (self._ancho * 0.2, (238, 105, 129)),
            (self._ancho * 0.79, (255, 206, 75)),
            (self._ancho * 0.91, (183, 135, 220)),
        )
        for posicion_x, color in flores:
            _dibujar_flor(pantalla, round(posicion_x), base_y, escala, color)


class _Jugador(EntidadBase):
    def actualizar(
        self,
        dt: float,
        solidos: Iterable[pygame.Rect] = (),
        limites: pygame.Rect | None = None,
    ) -> None:
        if not isfinite(dt) or dt < 0:
            raise ValueError("dt debe ser un número finito mayor o igual a cero.")

        direccion = pygame.Vector2(
            self._direccion_eje(self.TECLAS_IZQUIERDA, self.TECLAS_DERECHA),
            self._direccion_eje(self.TECLAS_ARRIBA, self.TECLAS_ABAJO),
        )
        if direccion.length_squared() > 0:
            direccion.normalize_ip()

        self.vx = direccion.x * self.VELOCIDAD_CONTROL
        self.vy = direccion.y * self.VELOCIDAD_CONTROL
        self.resolver_colisiones_aabb(dt, solidos, limites)


class EscenaNivel1(EscenaBase):
    """Huerta educativa con riego, plagas, mariposas y cultivos protegidos."""

    ANCHO_JUGADOR = 68
    ALTO_JUGADOR = 148
    MARGEN_SUELO = 12
    TECLA_REGAR = pygame.K_e
    TECLA_JABON = pygame.K_f
    RADIO_INTERACCION = 125.0
    RADIO_JABON = 175.0
    ALTURA_CESPED = 0.44
    FILAS_PLANTAS = 6
    COLUMNAS_PLANTAS = 5
    DURACION_RIEGO = 0.8
    INTERVALO_PLAGAS = 7.0
    MAX_PLAGAS = 4
    RADIO_PROTECCION_ESPANTAPAJAROS = 46
    DURACION_EFECTO = 0.45
    RECARGA_JABON = 1.0
    DURACION_TRANSICION_FINAL = 6.0
    DURACION_CRECIMIENTO_FINAL = 2.5
    TECLAS_VOLVER_MENU = (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_m)
    TECLA_REINICIAR = pygame.K_r
    TECLA_PAUSA = pygame.K_ESCAPE

    def __init__(
        self,
        al_volver_menu: Callable[[], None] | None = None,
        al_reiniciar: Callable[[], None] | None = None,
        gestor_audio: GestorAudio | None = None,
    ) -> None:
        self._al_volver_menu = al_volver_menu
        self._al_reiniciar = al_reiniciar
        self._gestor_audio = gestor_audio
        self._fuente_instruccion = pygame.font.Font(None, 20)
        self._fuente_ensenanza = pygame.font.Font(None, 28)
        self._fuente_ensenanza.set_bold(True)
        self._fuente_titulo_final = pygame.font.Font(None, 54)
        self._fuente_texto_final = pygame.font.Font(None, 28)
        self._fuente_boton_final = pygame.font.Font(None, 30)
        self._fuente_titulo_pausa = pygame.font.Font(None, 54)
        self._fuente_texto_pausa = pygame.font.Font(None, 27)
        self._fuente_boton_pausa = pygame.font.Font(None, 28)
        self._emisor_particulas = EmisorParticulas()
        self.reiniciar()

    def reiniciar(self) -> None:
        """Restablece el estado para que una nueva partida empiece desde cero."""
        self._emisor_particulas.limpiar()
        self._jugador = _Jugador(
            round(960 * 0.27 - self.ANCHO_JUGADOR / 2),
            540 - self.ALTO_JUGADOR - self.MARGEN_SUELO,
            self.ANCHO_JUGADOR,
            self.ALTO_JUGADOR,
            g=0.0,
        )
        self._plantas = [
            Planta(necesita_agua=True)
            for _ in range(self.FILAS_PLANTAS * self.COLUMNAS_PLANTAS)
        ]
        self._plagas: list[Plaga] = []
        self._mariposas: list[Mariposa] = []
        self._pajaros = [
            Pajaro(round(960 * 0.18), round(540 * 0.37), fase=0.0),
            Pajaro(round(960 * 0.53), round(540 * 0.31), fase=2.1),
            Pajaro(round(960 * 0.84), round(540 * 0.39), fase=4.2),
        ]
        self._indice_planta_regando: int | None = None
        self._tiempo_riego = 0.0
        self._tiempo_creacion_plaga = 4.0
        self._tiempo_efecto_pajaros = 0.0
        self._tiempo_efecto_jabon = 0.0
        self._recarga_jabon = 0.0
        self._tiempo_transicion_final: float | None = None
        self._crecimiento_final = 0.0
        self._final_completado = False
        self._mensaje = "Cuida la huerta: riega y protege cada planta."
        self._mensaje_ensenanza = False
        self._tiempo_mensaje = 3.0
        self._pausado = False
        self._ancho_pantalla = 960
        self._alto_pantalla = 540
        self.limites_pantalla = pygame.Rect(0, 0, self._ancho_pantalla, self._alto_pantalla)
        self._cantero = self._crear_geometria_escena(
            self._ancho_pantalla,
            self._alto_pantalla,
        )
        self._escala_escena = 1.0
        self._boton_volver_menu = pygame.Rect(0, 0, 1, 1)
        self._boton_reiniciar = pygame.Rect(0, 0, 1, 1)
        self._boton_pausa = pygame.Rect(0, 0, 1, 1)

    def procesar_eventos(self, eventos: Iterable[pygame.event.Event]) -> None:
        if self._final_completado:
            for evento in eventos:
                if evento.type == pygame.KEYDOWN:
                    if evento.key in self.TECLAS_VOLVER_MENU:
                        if self._al_volver_menu is not None:
                            self._al_volver_menu()
                        return
                    if evento.key == self.TECLA_REINICIAR:
                        if self._al_reiniciar is not None:
                            self._al_reiniciar()
                        return
                if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                    if self._boton_volver_menu.collidepoint(evento.pos):
                        if self._al_volver_menu is not None:
                            self._al_volver_menu()
                        return
                    if self._boton_reiniciar.collidepoint(evento.pos):
                        if self._al_reiniciar is not None:
                            self._al_reiniciar()
                        return
            return

        eventos = tuple(eventos)
        if self._pausado:
            for evento in eventos:
                if evento.type == pygame.KEYDOWN:
                    if evento.key == self.TECLA_PAUSA:
                        self._establecer_pausa(False)
                        return
                    if evento.key == self.TECLA_REINICIAR:
                        self._reiniciar_desde_pausa()
                        return
                    if evento.key in self.TECLAS_VOLVER_MENU:
                        self._volver_al_menu_desde_pausa()
                        return
                if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                    if self._boton_pausa.collidepoint(evento.pos):
                        self._establecer_pausa(False)
                        return
                    if self._boton_volver_menu.collidepoint(evento.pos):
                        self._volver_al_menu_desde_pausa()
                        return
                    if self._boton_reiniciar.collidepoint(evento.pos):
                        self._reiniciar_desde_pausa()
                        return
            return

        if self._tiempo_transicion_final is not None:
            return

        for evento in eventos:
            if evento.type == pygame.KEYDOWN and evento.key == self.TECLA_PAUSA:
                self._establecer_pausa(True)
                return
            if (
                evento.type == pygame.MOUSEBUTTONDOWN
                and evento.button == 1
                and self._boton_pausa.collidepoint(evento.pos)
            ):
                self._establecer_pausa(True)
                return

        self._jugador.procesar_eventos(eventos)
        for evento in eventos:
            if evento.type == pygame.KEYDOWN:
                if evento.key == self.TECLA_REGAR:
                    self._regar_planta_cercana()
                elif evento.key == self.TECLA_JABON:
                    self._usar_jabon_potasico()

    def actualizar(self, dt: float) -> None:
        if self._pausado:
            return
        self._emisor_particulas.actualizar(dt)
        if self._tiempo_transicion_final is not None:
            self._tiempo_transicion_final = min(
                self.DURACION_TRANSICION_FINAL,
                self._tiempo_transicion_final + dt,
            )
            self._crecimiento_final = min(
                1.0,
                self._tiempo_transicion_final / self.DURACION_CRECIMIENTO_FINAL,
            )
            self._final_completado = (
                self._tiempo_transicion_final >= self.DURACION_TRANSICION_FINAL
            )
            return

        self._jugador.actualizar(dt, limites=self.limites_pantalla)
        self._tiempo_efecto_pajaros += dt
        if self._tiempo_efecto_pajaros >= 10.0:
            if self._gestor_audio is not None:
                self._gestor_audio.reproducir_efecto(EFECTO_PAJAROS)
            self._tiempo_efecto_pajaros = 0.0
        self._tiempo_efecto_jabon = max(0.0, self._tiempo_efecto_jabon - dt)
        self._recarga_jabon = max(0.0, self._recarga_jabon - dt)
        self._tiempo_mensaje = max(0.0, self._tiempo_mensaje - dt)

        if self._indice_planta_regando is not None:
            self._tiempo_riego += dt
            if self._tiempo_riego >= self.DURACION_RIEGO:
                planta = self._plantas[self._indice_planta_regando]
                planta.regar()
                if self._gestor_audio is not None:
                    self._gestor_audio.reproducir_efecto(EFECTO_RIEGO)
                self._mostrar_mensaje(
                    "¡La luz solar es fundamental para el crecimiento de las plantas!",
                    ensenanza=True,
                )
                self._indice_planta_regando = None
                self._tiempo_riego = 0.0

        if self._iniciar_final_si_corresponde():
            return

        self._tiempo_creacion_plaga -= dt
        if self._tiempo_creacion_plaga <= 0:
            if len(self._plagas) < self.MAX_PLAGAS and any(
                not planta.marchita for planta in self._plantas
            ):
                self._crear_plaga()
            self._tiempo_creacion_plaga = self.INTERVALO_PLAGAS

        objetivos = [
            (indice, posicion)
            for indice, (planta, posicion) in enumerate(
                zip(self._plantas, self._posiciones_plantas())
            )
            if not planta.marchita
        ]
        for plaga in self._plagas:
            indice_comido = plaga.actualizar(
                dt,
                self._jugador.hitbox,
                objetivos,
            )
            if indice_comido is not None:
                self._plantas[indice_comido].comer()
                self._mostrar_mensaje(
                    "¡Una planta necesita ayuda! Riégala para que vuelva a florecer."
                )

        escala = self._alto_pantalla / 540
        limites_mariposas = self._cantero.inflate(
            -round(24 * escala),
            -round(24 * escala),
        )
        limites_pantalla = pygame.Rect(
            0,
            0,
            self._ancho_pantalla,
            self._alto_pantalla,
        )
        self._mariposas = [
            mariposa
            for mariposa in self._mariposas
            if mariposa.actualizar(dt, limites_mariposas, limites_pantalla)
        ]

        limites_pajaros = pygame.Rect(
            round(self._ancho_pantalla * 0.025),
            round(self._alto_pantalla * 0.06),
            round(self._ancho_pantalla * 0.95),
            round(self._alto_pantalla * 0.88),
        )
        zona_protegida = self._cantero.inflate(
            round(self.RADIO_PROTECCION_ESPANTAPAJAROS * escala),
            round(self.RADIO_PROTECCION_ESPANTAPAJAROS * escala),
        )
        espantapajaros = self._posicion_espantapajaros()
        for pajaro in self._pajaros:
            pajaro.actualizar(
                dt,
                limites_pajaros,
                zona_protegida,
                espantapajaros,
            )

        self._iniciar_final_si_corresponde()

    def dibujar(self, pantalla: pygame.Surface) -> None:
        ancho, alto = pantalla.get_size()
        linea_cesped = round(alto * self.ALTURA_CESPED)
        if (ancho, alto) != (self._ancho_pantalla, self._alto_pantalla):
            self._ancho_pantalla = ancho
            self._alto_pantalla = alto
            self.limites_pantalla = pygame.Rect(0, 0, ancho, alto)
            self._cantero = self._crear_geometria_escena(ancho, alto)
        self._escala_escena = alto / 540

        pantalla.fill((156, 211, 235))
        self._dibujar_fondo(pantalla, ancho, alto)
        pygame.draw.circle(
            pantalla,
            (255, 220, 95),
            (int(ancho * 0.84), int(alto * 0.17)),
            int(alto * 0.07),
        )
        self._dibujar_cielo_nublado(pantalla, ancho, alto)
        pygame.draw.rect(
            pantalla,
            (104, 173, 86),
            (0, linea_cesped, ancho, alto - linea_cesped),
        )

        self._dibujar_cantero(pantalla, alto)
        self._dibujar_flores_cesped(pantalla, ancho, alto)
        self._dibujar_pajaros(pantalla, alto)
        self._dibujar_mariposas(pantalla, alto)
        self._dibujar_espantapajaros(pantalla, alto)
        self._dibujar_plagas(pantalla, alto)
        objetivo_riego = None
        if self._indice_planta_regando is not None:
            objetivo_riego = self._posiciones_plantas()[self._indice_planta_regando]
        self._dibujar_jardinero(
            pantalla,
            round(self._jugador.x + self._jugador.hitbox.width / 2),
            round(self._jugador.y + self._jugador.hitbox.height),
            alto,
            objetivo_riego,
        )
        self._dibujar_efecto_jabon(pantalla, alto)
        self._emisor_particulas.dibujar(pantalla)
        self._dibujar_lluvia_final(pantalla, ancho, alto)
        if self._final_completado:
            self._dibujar_pantalla_final(pantalla)
        else:
            self._dibujar_estado_huerta(pantalla)
        if not self._final_completado and self._tiempo_transicion_final is None:
            if self._pausado:
                self._dibujar_pantalla_pausa(pantalla)
            self._dibujar_boton_pausa(pantalla)

    def _dibujar_fondo(self, pantalla: pygame.Surface, ancho: int, alto: int) -> None:
        escala = alto / 540
        linea_cesped = round(alto * self.ALTURA_CESPED)
        pygame.draw.rect(pantalla, (169, 222, 239), (0, 0, ancho, linea_cesped))
        pygame.draw.rect(
            pantalla,
            (133, 196, 103),
            (0, linea_cesped, ancho, alto - linea_cesped),
        )

        # Tejas de piedra en el caminito y matas geométricas para dar aspecto pixel art.
        camino_y = linea_cesped + round(16 * escala)
        pygame.draw.rect(pantalla, (210, 190, 133), (0, camino_y, ancho, max(1, round(20 * escala))))
        pygame.draw.rect(pantalla, (230, 211, 158), (0, camino_y, ancho, max(1, round(4 * escala))))
        for indice in range(10):
            x = indice * ancho // 9
            pygame.draw.rect(
                pantalla,
                (180, 161, 119),
                (x, camino_y + round(7 * escala), max(1, round(24 * escala)), max(1, round(3 * escala))),
            )

        for indice in range(13):
            x = (indice * 97 + 24) % max(1, ancho)
            y = linea_cesped + round((indice % 4) * 13 * escala)
            tono = (88, 161, 79) if indice % 2 else (97, 174, 84)
            pygame.draw.rect(
                pantalla,
                tono,
                (x, y, max(1, round(18 * escala)), max(1, round(8 * escala))),
            )
            pygame.draw.rect(
                pantalla,
                (177, 216, 112),
                (x + round(5 * escala), y - round(4 * escala), max(1, round(6 * escala)), max(1, round(4 * escala))),
            )

        for x_factor, y_factor in ((0.09, 0.44), (0.20, 0.44), (0.91, 0.44)):
            self._dibujar_arbusto(
                pantalla,
                round(ancho * x_factor),
                round(alto * y_factor),
                escala,
            )

        # Luz cenital cálida, dibujada con capas translúcidas.
        luz = pygame.Surface((ancho, alto), pygame.SRCALPHA)
        pygame.draw.polygon(
            luz,
            (255, 246, 165, 28),
            ((ancho * 0.68, 0), (ancho, 0), (ancho, alto * 0.6)),
        )
        pygame.draw.circle(
            luz,
            (255, 245, 175, 45),
            (int(ancho * 0.84), int(alto * 0.16)),
            max(1, int(alto * 0.16)),
        )
        pantalla.blit(luz, (0, 0))

    def _dibujar_flores_cesped(
        self,
        pantalla: pygame.Surface,
        ancho: int,
        alto: int,
    ) -> None:
        escala = alto / 540
        flores = (
            (0.045, 0.56, (238, 105, 129)),
            (0.075, 0.67, (255, 206, 75)),
            (0.045, 0.78, (183, 135, 220)),
            (0.075, 0.89, (255, 150, 89)),
            (0.955, 0.56, (183, 135, 220)),
            (0.925, 0.67, (255, 150, 89)),
            (0.955, 0.78, (255, 206, 75)),
            (0.925, 0.89, (238, 105, 129)),
        )
        for factor_x, factor_y, color in flores:
            _dibujar_flor(
                pantalla,
                round(ancho * factor_x),
                round(alto * factor_y),
                escala,
                color,
            )

    def _dibujar_cielo_nublado(
        self,
        pantalla: pygame.Surface,
        ancho: int,
        alto: int,
    ) -> None:
        if self._tiempo_transicion_final is None:
            return

        progreso = min(1.0, self._tiempo_transicion_final / 1.8)
        alto_cielo = round(alto * self.ALTURA_CESPED)
        cielo = pygame.Surface((ancho, alto_cielo), pygame.SRCALPHA)
        cielo.fill((86, 101, 119, round(165 * progreso)))
        pantalla.blit(cielo, (0, 0))

        nubes = pygame.Surface((ancho, alto_cielo), pygame.SRCALPHA)
        escala = alto / 540
        alpha = round(245 * progreso)
        for indice, factor_x in enumerate((0.2, 0.5, 0.8)):
            x = round(
                ancho * factor_x
                + sin(self._tiempo_transicion_final * 0.35 + indice) * 16 * escala
            )
            y = round(alto * (0.13 + indice % 2 * 0.08))
            radio = round(25 * escala)
            gris = (124, 137, 153, alpha)
            gris_claro = (158, 169, 181, alpha)
            pygame.draw.ellipse(
                nubes,
                gris,
                (x - radio * 2, y - radio // 2, radio * 4, radio * 2),
            )
            pygame.draw.circle(nubes, gris, (x - radio, y), radio)
            pygame.draw.circle(nubes, gris_claro, (x, y - radio // 2), round(radio * 1.2))
            pygame.draw.circle(nubes, gris, (x + radio, y), radio)
        pantalla.blit(nubes, (0, 0))

    def _dibujar_lluvia_final(
        self,
        pantalla: pygame.Surface,
        ancho: int,
        alto: int,
    ) -> None:
        if self._tiempo_transicion_final is None:
            return

        intensidad = min(1.0, max(0.0, (self._tiempo_transicion_final - 1.2) / 1.5))
        if intensidad == 0:
            return

        escala = alto / 540
        lluvia = pygame.Surface((ancho, alto), pygame.SRCALPHA)
        color = (190, 219, 236, round(175 * intensidad))
        desplazamiento = round(self._tiempo_transicion_final * 430 * escala)
        for indice in range(72):
            x = (indice * 83 + desplazamiento) % max(1, ancho)
            y = (indice * 59 + desplazamiento) % max(1, alto)
            pygame.draw.line(
                lluvia,
                color,
                (x, y),
                (x - round(4 * escala), y + round(14 * escala)),
                max(1, round(2 * escala)),
            )
        pantalla.blit(lluvia, (0, 0))

    def _dibujar_pantalla_final(self, pantalla: pygame.Surface) -> None:
        ancho, alto = pantalla.get_size()
        sombra = pygame.Surface((ancho, alto), pygame.SRCALPHA)
        sombra.fill((29, 48, 57, 110))
        pantalla.blit(sombra, (0, 0))

        panel = pygame.Rect(
            round(ancho * 0.13),
            round(alto * 0.18),
            round(ancho * 0.74),
            round(alto * 0.64),
        )
        pygame.draw.rect(pantalla, (42, 75, 58), panel.move(0, 6), border_radius=22)
        pygame.draw.rect(pantalla, (250, 245, 215), panel, border_radius=22)
        pygame.draw.rect(
            pantalla,
            (132, 194, 99),
            panel,
            width=5,
            border_radius=22,
        )

        titulo = self._fuente_titulo_final.render("¡LO LOGRASTE!", True, (45, 112, 67))
        pantalla.blit(titulo, titulo.get_rect(center=(ancho // 2, round(alto * 0.31))))
        ensenanza = self._fuente_texto_final.render(
            "Cuidar las plantas es cuidar la vida.",
            True,
            VERDE_OSCURO,
        )
        pantalla.blit(
            ensenanza,
            ensenanza.get_rect(center=(ancho // 2, round(alto * 0.47))),
        )
        pregunta = self._fuente_texto_final.render("¿Qué quieres hacer?", True, VERDE_OSCURO)
        pantalla.blit(pregunta, pregunta.get_rect(center=(ancho // 2, round(alto * 0.59))))

        ancho_boton = round(ancho * 0.28)
        alto_boton = round(alto * 0.1)
        y_boton = round(alto * 0.68)
        self._boton_volver_menu = pygame.Rect(
            round(ancho * 0.19),
            y_boton,
            ancho_boton,
            alto_boton,
        )
        self._boton_reiniciar = pygame.Rect(
            round(ancho * 0.53),
            y_boton,
            ancho_boton,
            alto_boton,
        )
        pygame.draw.rect(
            pantalla,
            (37, 112, 68),
            self._boton_volver_menu.move(0, 4),
            border_radius=14,
        )
        pygame.draw.rect(
            pantalla,
            (75, 181, 91),
            self._boton_volver_menu,
            border_radius=14,
        )
        texto_menu = self._fuente_boton_final.render("MENÚ | M", True, (255, 255, 226))
        pantalla.blit(texto_menu, texto_menu.get_rect(center=self._boton_volver_menu.center))
        pygame.draw.rect(
            pantalla,
            (37, 112, 68),
            self._boton_reiniciar.move(0, 4),
            border_radius=14,
        )
        pygame.draw.rect(
            pantalla,
            (75, 181, 91),
            self._boton_reiniciar,
            border_radius=14,
        )
        texto_reiniciar = self._fuente_boton_final.render(
            "REINICIAR | R",
            True,
            (255, 255, 226),
        )
        pantalla.blit(
            texto_reiniciar,
            texto_reiniciar.get_rect(center=self._boton_reiniciar.center),
        )

    def _dibujar_pantalla_pausa(self, pantalla: pygame.Surface) -> None:
        ancho, alto = pantalla.get_size()
        sombra = pygame.Surface((ancho, alto), pygame.SRCALPHA)
        sombra.fill((24, 43, 35, 155))
        pantalla.blit(sombra, (0, 0))

        panel = pygame.Rect(
            round(ancho * 0.14),
            round(alto * 0.24),
            round(ancho * 0.72),
            round(alto * 0.52),
        )
        pygame.draw.rect(pantalla, (42, 75, 58), panel.move(0, 6), border_radius=22)
        pygame.draw.rect(pantalla, (250, 245, 215), panel, border_radius=22)
        pygame.draw.rect(pantalla, (132, 194, 99), panel, width=5, border_radius=22)

        titulo = self._fuente_titulo_pausa.render("JUEGO EN PAUSA", True, (45, 112, 67))
        pantalla.blit(
            titulo,
            titulo.get_rect(center=(ancho // 2, round(alto * 0.36))),
        )
        continuar = self._fuente_texto_pausa.render(
            "Pulsa ESC o el icono para continuar",
            True,
            VERDE_OSCURO,
        )
        pantalla.blit(
            continuar,
            continuar.get_rect(center=(ancho // 2, round(alto * 0.46))),
        )

        ancho_boton = round(ancho * 0.29)
        alto_boton = round(alto * 0.11)
        y_boton = round(alto * 0.56)
        self._boton_volver_menu = pygame.Rect(
            round(ancho * 0.19),
            y_boton,
            ancho_boton,
            alto_boton,
        )
        self._boton_reiniciar = pygame.Rect(
            round(ancho * 0.52),
            y_boton,
            ancho_boton,
            alto_boton,
        )
        for boton in (self._boton_volver_menu, self._boton_reiniciar):
            pygame.draw.rect(pantalla, (37, 112, 68), boton.move(0, 4), border_radius=14)
            pygame.draw.rect(pantalla, (75, 181, 91), boton, border_radius=14)

        texto_menu = self._fuente_boton_pausa.render("MENÚ | M", True, (255, 255, 226))
        pantalla.blit(texto_menu, texto_menu.get_rect(center=self._boton_volver_menu.center))
        texto_reiniciar = self._fuente_boton_pausa.render(
            "REINICIAR | R",
            True,
            (255, 255, 226),
        )
        pantalla.blit(
            texto_reiniciar,
            texto_reiniciar.get_rect(center=self._boton_reiniciar.center),
        )

    def _dibujar_boton_pausa(self, pantalla: pygame.Surface) -> None:
        alto = pantalla.get_height()
        escala = alto / 540
        lado = max(36, round(48 * escala))
        margen = max(10, round(14 * escala))
        self._boton_pausa = pygame.Rect(margen, round(74 * escala), lado, lado)
        pygame.draw.rect(
            pantalla,
            (47, 94, 58),
            self._boton_pausa,
            border_radius=max(6, round(9 * escala)),
        )
        pygame.draw.rect(
            pantalla,
            (255, 247, 211),
            self._boton_pausa,
            width=max(1, round(2 * escala)),
            border_radius=max(6, round(9 * escala)),
        )
        centro_x, centro_y = self._boton_pausa.center
        if self._pausado:
            pygame.draw.polygon(
                pantalla,
                (255, 247, 211),
                (
                    (centro_x - round(5 * escala), centro_y - round(9 * escala)),
                    (centro_x + round(9 * escala), centro_y),
                    (centro_x - round(5 * escala), centro_y + round(9 * escala)),
                ),
            )
        else:
            ancho_barra = max(2, round(5 * escala))
            alto_barra = round(18 * escala)
            for desplazamiento in (-round(5 * escala), round(5 * escala)):
                pygame.draw.rect(
                    pantalla,
                    (255, 247, 211),
                    (
                        centro_x + desplazamiento - ancho_barra // 2,
                        centro_y - alto_barra // 2,
                        ancho_barra,
                        alto_barra,
                    ),
                    border_radius=max(1, round(2 * escala)),
                )

    def _establecer_pausa(self, pausado: bool) -> None:
        if self._pausado == pausado:
            return
        self._pausado = pausado
        if self._gestor_audio is not None:
            if pausado:
                self._gestor_audio.pausar()
            else:
                self._gestor_audio.reanudar()

    def _reiniciar_desde_pausa(self) -> None:
        if self._al_reiniciar is not None:
            self._establecer_pausa(False)
            self._al_reiniciar()

    def _volver_al_menu_desde_pausa(self) -> None:
        if self._al_volver_menu is not None:
            self._establecer_pausa(False)
            self._al_volver_menu()

    def _iniciar_final_si_corresponde(self) -> bool:
        plantas_cuidadas = sum(
            not planta.necesita_agua and not planta.marchita
            for planta in self._plantas
        )
        if plantas_cuidadas < len(self._plantas):
            return False

        self._tiempo_transicion_final = 0.0
        self._crecimiento_final = 0.0
        self._plagas.clear()
        self._indice_planta_regando = None
        if self._gestor_audio is not None:
            self._gestor_audio.reproducir_musica(MUSICA_FINAL)
            self._gestor_audio.reproducir_efecto(EFECTO_TRUENOS)
            self._gestor_audio.reproducir_efecto(EFECTO_LLUVIA)
        self._mostrar_mensaje(
            "¡La lluvia es una bendición para el cultivo!",
            ensenanza=True,
        )
        return True

    def _dibujar_arbusto(
        self,
        pantalla: pygame.Surface,
        x: int,
        y: int,
        escala: float,
    ) -> None:
        tamano = max(2, round(12 * escala))
        pygame.draw.rect(pantalla, (44, 115, 64), (x - tamano, y, tamano * 5, tamano * 2))
        for dx, dy, color in (
            (0, 0, (52, 140, 70)),
            (tamano, -tamano, (75, 166, 76)),
            (tamano * 2, 0, (93, 181, 82)),
            (tamano * 3, -tamano, (65, 151, 71)),
        ):
            pygame.draw.rect(pantalla, color, (x + dx, y + dy, tamano * 2, tamano * 2))
        for dx in (tamano, tamano * 3):
            pygame.draw.rect(pantalla, (203, 223, 104), (x + dx, y + tamano // 2, tamano // 2, tamano // 2))

    def _dibujar_estado_huerta(self, pantalla: pygame.Surface) -> None:
        if self._tiempo_mensaje > 0:
            if self._mensaje_ensenanza:
                mensaje = self._fuente_ensenanza.render(
                    self._mensaje,
                    True,
                    (49, 103, 53),
                )
                placa = mensaje.get_rect(
                    midtop=(
                        pantalla.get_width() // 2,
                        max(78, round(pantalla.get_height() * 0.12)) + 12,
                    )
                )
                placa.inflate_ip(36, 24)
                pygame.draw.rect(
                    pantalla,
                    (47, 94, 58),
                    placa.move(0, 5),
                    border_radius=14,
                )
                pygame.draw.rect(pantalla, (255, 245, 180), placa, border_radius=14)
                pygame.draw.rect(
                    pantalla,
                    (246, 165, 55),
                    placa,
                    width=4,
                    border_radius=14,
                )
                pantalla.blit(mensaje, mensaje.get_rect(center=placa.center))
            else:
                mensaje = self._fuente_instruccion.render(
                    self._mensaje,
                    True,
                    (255, 255, 226),
                )
                placa = mensaje.get_rect(
                    midbottom=(pantalla.get_width() // 2, pantalla.get_height() - 12)
                )
                placa.inflate_ip(22, 14)
                pygame.draw.rect(pantalla, (48, 96, 59), placa, border_radius=9)
                pantalla.blit(mensaje, mensaje.get_rect(center=placa.center))

        plantas_cuidadas = sum(
            not planta.necesita_agua and not planta.marchita
            for planta in self._plantas
        )
        texto = self._fuente_instruccion.render(
            f"Plantas cuidadas: {plantas_cuidadas}/{len(self._plantas)}",
            True,
            (255, 255, 226),
        )
        placa = texto.get_rect(topright=(pantalla.get_width() - 14, 14))
        pygame.draw.rect(pantalla, (47, 94, 58), placa.inflate(18, 12), border_radius=8)
        pantalla.blit(texto, placa)
        spray = "Jabón listo" if self._recarga_jabon == 0 else "Jabón recargando"
        indicador = self._fuente_instruccion.render(spray, True, (255, 255, 226))
        placa_spray = indicador.get_rect(topright=(pantalla.get_width() - 14, 44))
        pantalla.blit(indicador, placa_spray)

    def _mostrar_mensaje(self, mensaje: str, *, ensenanza: bool = False) -> None:
        self._mensaje = mensaje
        self._mensaje_ensenanza = ensenanza
        self._tiempo_mensaje = 2.8

    def _crear_plaga(self) -> None:
        turno = len(self._plagas) % 4
        ancho, alto = self._ancho_pantalla, self._alto_pantalla
        entradas = (
            (round(ancho * 0.04), round(alto * 0.70)),
            (round(ancho * 0.96), round(alto * 0.72)),
            (round(ancho * 0.20), round(alto * 0.94)),
            (round(ancho * 0.88), round(alto * 0.94)),
        )
        x, y = entradas[turno]
        self._plagas.append(Plaga(x, y, velocidad=38.0 + turno * 3))
        if self._gestor_audio is not None:
            self._gestor_audio.reproducir_efecto(EFECTO_INSECTOS)

    def _dibujar_mariposas(self, pantalla: pygame.Surface, alto: int) -> None:
        escala = alto / 540
        colores = (
            (255, 145, 94),
            (255, 217, 88),
            (185, 132, 237),
            (99, 204, 219),
        )
        for indice, mariposa in enumerate(self._mariposas):
            x, y = round(mariposa.posicion.x), round(mariposa.posicion.y)
            batir = abs(sin(mariposa.animacion * 12 + mariposa.fase))
            ala = max(2, round((7 + 4 * batir) * escala))
            alto_ala = max(2, round(7 * escala))
            color = colores[indice % len(colores)]
            color_claro = tuple(min(255, canal + 35) for canal in color)
            pygame.draw.ellipse(
                pantalla,
                color,
                (x - ala, y - alto_ala, ala + 1, alto_ala * 2),
            )
            pygame.draw.ellipse(
                pantalla,
                color_claro,
                (x, y - alto_ala, ala + 1, alto_ala * 2),
            )
            pygame.draw.line(
                pantalla,
                (76, 57, 48),
                (x, y - round(5 * escala)),
                (x, y + round(5 * escala)),
                max(1, round(2 * escala)),
            )
            pygame.draw.line(
                pantalla,
                (76, 57, 48),
                (x, y - round(4 * escala)),
                (x - round(4 * escala), y - round(8 * escala)),
                max(1, round(1 * escala)),
            )
            pygame.draw.line(
                pantalla,
                (76, 57, 48),
                (x, y - round(4 * escala)),
                (x + round(4 * escala), y - round(8 * escala)),
                max(1, round(1 * escala)),
            )

    def _dibujar_pajaros(self, pantalla: pygame.Surface, alto: int) -> None:
        escala = alto / 540
        for pajaro in self._pajaros:
            x, y = round(pajaro.posicion.x), round(pajaro.posicion.y)
            aleteo = sin(pajaro.animacion * 11 + pajaro.fase)
            elevacion_ala = round(aleteo * 5 * escala)
            pygame.draw.ellipse(
                pantalla,
                (67, 78, 71),
                (x - round(10 * escala), y - round(4 * escala), max(1, round(20 * escala)), max(1, round(9 * escala))),
            )
            pygame.draw.ellipse(
                pantalla,
                (91, 101, 88),
                (
                    x - round(5 * escala),
                    y - round(9 * escala) - elevacion_ala,
                    max(1, round(11 * escala)),
                    max(1, round(10 * escala)),
                ),
            )
            pygame.draw.circle(
                pantalla,
                (255, 239, 185),
                (x + round(7 * escala), y - round(2 * escala)),
                max(1, round(2 * escala)),
            )
            pygame.draw.polygon(
                pantalla,
                (237, 167, 66),
                (
                    (x + round(10 * escala), y),
                    (x + round(17 * escala), y + round(2 * escala)),
                    (x + round(10 * escala), y + round(3 * escala)),
                ),
            )

    def _dibujar_espantapajaros(self, pantalla: pygame.Surface, alto: int) -> None:
        escala = alto / 540
        x, base_y = self._posicion_espantapajaros()

        def escalar(valor: float) -> int:
            return max(1, round(valor * escala))

        pygame.draw.line(
            pantalla,
            (112, 72, 43),
            (x, base_y - escalar(55)),
            (x, base_y),
            escalar(7),
        )
        pygame.draw.line(
            pantalla,
            (139, 90, 50),
            (x - escalar(24), base_y - escalar(45)),
            (x + escalar(24), base_y - escalar(45)),
            escalar(5),
        )
        pygame.draw.polygon(
            pantalla,
            (227, 128, 57),
            (
                (x - escalar(18), base_y - escalar(47)),
                (x + escalar(18), base_y - escalar(47)),
                (x + escalar(13), base_y - escalar(17)),
                (x, base_y - escalar(11)),
                (x - escalar(13), base_y - escalar(17)),
            ),
        )
        pygame.draw.circle(
            pantalla,
            (238, 190, 126),
            (x, base_y - escalar(62)),
            escalar(12),
        )
        pygame.draw.ellipse(
            pantalla,
            (87, 57, 39),
            (x - escalar(17), base_y - escalar(75), escalar(34), escalar(8)),
        )
        pygame.draw.rect(
            pantalla,
            (112, 72, 43),
            (x - escalar(9), base_y - escalar(82), escalar(18), escalar(9)),
        )
        pygame.draw.circle(
            pantalla,
            (52, 65, 42),
            (x - escalar(4), base_y - escalar(63)),
            escalar(1.5),
        )
        pygame.draw.circle(
            pantalla,
            (52, 65, 42),
            (x + escalar(4), base_y - escalar(63)),
            escalar(1.5),
        )
        pygame.draw.arc(
            pantalla,
            (131, 71, 48),
            (x - escalar(5), base_y - escalar(61), escalar(10), escalar(8)),
            3.4,
            5.9,
            max(1, escalar(1.5)),
        )
        for dx in (-1, 1):
            pygame.draw.line(
                pantalla,
                (225, 196, 114),
                (x + dx * escalar(20), base_y - escalar(45)),
                (x + dx * escalar(29), base_y - escalar(54)),
                escalar(2),
            )

    def _posicion_espantapajaros(self) -> tuple[int, int]:
        return (
            round(self._ancho_pantalla * 0.055),
            round(self._alto_pantalla * 0.86),
        )

    def _dibujar_plagas(self, pantalla: pygame.Surface, alto: int) -> None:
        escala = alto / 540
        for plaga in self._plagas:
            x, y = round(plaga.posicion.x), round(plaga.posicion.y)
            oscilacion = round(escala) if int(plaga.animacion * 12) % 2 else 0
            self._dibujar_escarabajo_plaga(
                pantalla,
                x,
                y + oscilacion,
                escala,
            )

    def _dibujar_escarabajo_plaga(
        self,
        pantalla: pygame.Surface,
        x: int,
        y: int,
        escala: float,
    ) -> None:
        def punto(dx: int, dy: int) -> tuple[int, int]:
            return round(x + dx * escala), round(y + dy * escala)

        grosor = max(1, round(2 * escala))
        color_patas = (20, 39, 23)

        for origen, destino in (
            ((-5, -2), (-10, -7)),
            ((5, -2), (10, -7)),
            ((-6, 1), (-11, 2)),
            ((6, 1), (11, 2)),
            ((-5, 4), (-9, 9)),
            ((5, 4), (9, 9)),
        ):
            pygame.draw.line(
                pantalla,
                color_patas,
                punto(*origen),
                punto(*destino),
                grosor,
            )

        pygame.draw.ellipse(
            pantalla,
            (18, 43, 25),
            (
                round(x - 10 * escala),
                round(y - 7 * escala),
                max(1, round(20 * escala)),
                max(1, round(15 * escala)),
            ),
        )
        pygame.draw.ellipse(
            pantalla,
            (35, 67, 34),
            (
                round(x - 8 * escala),
                round(y - 6 * escala),
                max(1, round(16 * escala)),
                max(1, round(12 * escala)),
            ),
        )
        pygame.draw.line(
            pantalla,
            (65, 91, 43),
            punto(0, -5),
            punto(0, 5),
            max(1, round(1 * escala)),
        )
        pygame.draw.rect(
            pantalla,
            (72, 91, 42),
            (*punto(-5, -4), max(1, round(3 * escala)), max(1, round(2 * escala))),
        )
        pygame.draw.rect(
            pantalla,
            (24, 48, 26),
            (
                round(x + 7 * escala),
                round(y - 3 * escala),
                max(1, round(6 * escala)),
                max(1, round(6 * escala)),
            ),
        )
        pygame.draw.line(
            pantalla,
            color_patas,
            punto(10, -3),
            punto(13, -8),
            grosor,
        )
        pygame.draw.line(
            pantalla,
            color_patas,
            punto(12, -2),
            punto(16, -6),
            grosor,
        )
        pygame.draw.rect(
            pantalla,
            (177, 139, 62),
            (*punto(10, -2), max(1, round(2 * escala)), max(1, round(2 * escala))),
        )

    def _usar_jabon_potasico(self) -> bool:
        """Transforma en mariposas las plagas verdes dentro del alcance."""
        if self._recarga_jabon > 0:
            return False

        centro_x = self._jugador.x + self._jugador.hitbox.width / 2
        centro_y = self._jugador.y + self._jugador.hitbox.height / 2
        escala = self._alto_pantalla / 540
        alcance = self.RADIO_JABON * escala
        cercanas = [
            plaga
            for plaga in self._plagas
            if pygame.Vector2(centro_x, centro_y).distance_to(plaga.posicion) <= alcance
        ]
        self._tiempo_efecto_jabon = self.DURACION_EFECTO
        self._recarga_jabon = self.RECARGA_JABON
        if not cercanas:
            self._mostrar_mensaje("Acércate a las plagas para rociar jabón potásico.")
            return False

        for plaga in cercanas:
            centro_x, centro_y = plaga.hitbox.center
            self._emisor_particulas.emitir(centro_x, centro_y, cantidad=15)
            self._mariposas.append(
                Mariposa(
                    plaga.posicion.x,
                    plaga.posicion.y,
                    fase=len(self._mariposas) * 1.7,
                )
            )
            self._plagas.remove(plaga)
        self._mostrar_mensaje(
            "¡Alejar las plagas de nuestro huerto para nuestra tranquilidad!",
            ensenanza=True,
        )
        return True

    def _dibujar_efecto_jabon(self, pantalla: pygame.Surface, alto: int) -> None:
        if self._tiempo_efecto_jabon <= 0:
            return

        escala = alto / 540
        centro = (
            round(self._jugador.x + self._jugador.hitbox.width / 2),
            round(self._jugador.y + self._jugador.hitbox.height / 2),
        )
        progreso = 1 - self._tiempo_efecto_jabon / self.DURACION_EFECTO
        radio = round(self.RADIO_JABON * escala * (0.45 + 0.55 * progreso))
        nube = pygame.Surface(pantalla.get_size(), pygame.SRCALPHA)
        pygame.draw.circle(nube, (177, 241, 220, 34), centro, radio)
        pygame.draw.circle(nube, (209, 255, 235, 150), centro, radio, max(2, round(4 * escala)))
        for indice in range(8):
            angulo_x = ((indice * 47 + int(progreso * 90)) % 100 - 50) * escala
            angulo_y = ((indice * 31 + int(progreso * 75)) % 100 - 50) * escala
            pygame.draw.rect(
                nube,
                (228, 255, 239, 190),
                (round(centro[0] + angulo_x), round(centro[1] + angulo_y), max(2, round(5 * escala)), max(2, round(5 * escala))),
            )
        pantalla.blit(nube, (0, 0))

    def _crear_geometria_escena(
        self,
        ancho: int,
        alto: int,
    ) -> pygame.Rect:
        return pygame.Rect(
            round(ancho * 0.11),
            round(alto * self.ALTURA_CESPED),
            max(1, round(ancho * 0.78)),
            max(1, round(alto * 0.52)),
        )

    def _dibujar_jardinero(
        self,
        pantalla: pygame.Surface,
        x: int,
        y: int,
        alto: int,
        objetivo_riego: tuple[int, int] | None = None,
    ) -> None:
        escala = alto / 540

        def escalar(valor: float) -> int:
            return int(valor * escala)

        direccion_regadera = (
            1 if objetivo_riego is None or objetivo_riego[0] >= x else -1
        )

        pygame.draw.line(
            pantalla,
            (55, 75, 110),
            (x + escalar(-12), y + escalar(-28)),
            (x + escalar(-17), y),
            max(1, escalar(8)),
        )
        pygame.draw.line(
            pantalla,
            (55, 75, 110),
            (x + escalar(12), y + escalar(-28)),
            (x + escalar(17), y),
            max(1, escalar(8)),
        )
        pygame.draw.rect(
            pantalla,
            (65, 139, 86),
            (x + escalar(-22), y + escalar(-92), escalar(44), escalar(65)),
        )
        pygame.draw.line(
            pantalla,
            (230, 174, 126),
            (x + escalar(-18), y + escalar(-78)),
            (x + escalar(-34), y + escalar(-48)),
            max(1, escalar(7)),
        )
        pygame.draw.line(
            pantalla,
            (230, 174, 126),
            (x + escalar(18), y + escalar(-78)),
            (x + escalar(34), y + escalar(-52)),
            max(1, escalar(7)),
        )
        pygame.draw.circle(
            pantalla,
            (230, 174, 126),
            (x, y + escalar(-111)),
            max(1, escalar(19)),
        )
        pygame.draw.ellipse(
            pantalla,
            (126, 82, 47),
            (x + escalar(-24), y + escalar(-137), escalar(48), escalar(13)),
        )
        pygame.draw.rect(
            pantalla,
            (126, 82, 47),
            (x + escalar(-14), y + escalar(-148), escalar(28), escalar(14)),
        )
        self._dibujar_regadera(pantalla, x, y, escala, direccion_regadera)
        if objetivo_riego is not None:
            self._dibujar_gotas_riego(
                pantalla,
                x,
                y,
                escala,
                direccion_regadera,
                objetivo_riego,
            )

    def _dibujar_regadera(
        self,
        pantalla: pygame.Surface,
        x: int,
        y: int,
        escala: float,
        direccion: int,
    ) -> None:
        centro_x = x + int(direccion * 37 * escala)
        centro_y = y - int(74 * escala)
        ancho = max(1, int(25 * escala))
        alto = max(1, int(17 * escala))
        color_regadera = (71, 151, 174)
        color_borde = (42, 105, 127)

        pygame.draw.line(
            pantalla,
            color_borde,
            (x + int(direccion * 32 * escala), y - int(53 * escala)),
            (centro_x - int(direccion * 5 * escala), centro_y + int(4 * escala)),
            max(1, int(3 * escala)),
        )
        pygame.draw.ellipse(
            pantalla,
            color_borde,
            (centro_x - ancho // 2, centro_y - alto // 2, ancho, alto),
        )
        pygame.draw.ellipse(
            pantalla,
            color_regadera,
            (
                centro_x - ancho // 2 + max(1, int(2 * escala)),
                centro_y - alto // 2 + max(1, int(2 * escala)),
                max(1, ancho - int(4 * escala)),
                max(1, alto - int(4 * escala)),
            ),
        )
        pygame.draw.line(
            pantalla,
            color_borde,
            (centro_x + int(direccion * 9 * escala), centro_y - int(2 * escala)),
            (centro_x + int(direccion * 24 * escala), centro_y - int(8 * escala)),
            max(1, int(4 * escala)),
        )
        pygame.draw.line(
            pantalla,
            color_regadera,
            (centro_x + int(direccion * 22 * escala), centro_y - int(8 * escala)),
            (centro_x + int(direccion * 27 * escala), centro_y - int(8 * escala)),
            max(1, int(2 * escala)),
        )
        pygame.draw.line(
            pantalla,
            color_borde,
            (centro_x - int(direccion * 6 * escala), centro_y - int(6 * escala)),
            (centro_x - int(direccion * 3 * escala), centro_y - int(13 * escala)),
            max(1, int(2 * escala)),
        )
        pygame.draw.line(
            pantalla,
            color_borde,
            (centro_x - int(direccion * 3 * escala), centro_y - int(13 * escala)),
            (centro_x + int(direccion * 4 * escala), centro_y - int(13 * escala)),
            max(1, int(2 * escala)),
        )

    def _dibujar_gotas_riego(
        self,
        pantalla: pygame.Surface,
        x: int,
        y: int,
        escala: float,
        direccion: int,
        objetivo: tuple[int, int],
    ) -> None:
        centro_x = x + int(direccion * 37 * escala)
        centro_y = y - int(74 * escala)
        inicio = (
            centro_x + int(direccion * 27 * escala),
            centro_y - int(8 * escala),
        )
        destino = (objetivo[0], objetivo[1] + int(5 * escala))
        progreso = min(1.0, self._tiempo_riego / self.DURACION_RIEGO)

        # Los desfases producen gotas sucesivas a lo largo del trayecto hacia la planta.
        for desfase in (0.0, 0.22, 0.44):
            progreso_gota = max(
                0.0,
                min(1.0, (progreso - desfase) / (1.0 - desfase)),
            )
            if progreso_gota == 0:
                continue

            gota_x = round(inicio[0] + (destino[0] - inicio[0]) * progreso_gota)
            gota_y = round(
                inicio[1]
                + (destino[1] - inicio[1]) * progreso_gota
                + 14 * escala * progreso_gota * (1 - progreso_gota)
            )
            self._dibujar_gota(pantalla, gota_x, gota_y, escala)

    def _dibujar_cantero(self, pantalla: pygame.Surface, alto: int) -> None:
        escala = alto / 500

        pygame.draw.rect(
            pantalla,
            (88, 55, 39),
            self._cantero.inflate(round(12 * escala), round(12 * escala)),
        )
        pygame.draw.rect(pantalla, (159, 104, 60), self._cantero)
        pygame.draw.rect(
            pantalla,
            (189, 133, 74),
            (self._cantero.x, self._cantero.y, self._cantero.width, max(2, round(7 * escala))),
        )
        for fila in range(self.FILAS_PLANTAS):
            y = self._cantero.y + round((fila + 0.5) * self._cantero.height / self.FILAS_PLANTAS)
            pygame.draw.line(
                pantalla,
                (126, 78, 50),
                (self._cantero.x + round(7 * escala), y),
                (self._cantero.right - round(7 * escala), y),
                max(1, round(2 * escala)),
            )

        for indice, (planta, (centro_x, centro_y)) in enumerate(
            zip(self._plantas, self._posiciones_plantas())
        ):
            fila, columna = divmod(indice, self.COLUMNAS_PLANTAS)
            self._dibujar_planta(
                pantalla,
                centro_x,
                centro_y,
                escala,
                fila + columna,
                planta.necesita_agua,
                planta.marchita,
                self._crecimiento_final,
            )
            piedra_x = centro_x + round((indice % 2 * 2 - 1) * 31 * escala)
            pygame.draw.rect(
                pantalla,
                (207, 183, 132),
                (piedra_x, centro_y + round(13 * escala), max(2, round(8 * escala)), max(2, round(5 * escala))),
            )

    def _posiciones_plantas(self) -> list[tuple[int, int]]:
        cantero = self._cantero
        return [
            (
                cantero.x
                + int((columna + 0.5) * cantero.width / self.COLUMNAS_PLANTAS),
                cantero.y
                + int((fila + 0.65) * cantero.height / self.FILAS_PLANTAS),
            )
            for fila in range(self.FILAS_PLANTAS)
            for columna in range(self.COLUMNAS_PLANTAS)
        ]

    def _dibujar_planta(
        self,
        pantalla: pygame.Surface,
        x: int,
        y: int,
        escala: float,
        variacion: int,
        necesita_agua: bool,
        marchita: bool = False,
        crecimiento: float = 0.0,
    ) -> None:
        escala_planta = escala * (1 + 0.38 * crecimiento)

        def escalar(valor: float) -> int:
            return int(valor * escala_planta)

        if marchita:
            color_tallo, color_hojas = (112, 82, 55), (151, 105, 61)
        elif necesita_agua:
            color_tallo, color_hojas = (130, 111, 63), (174, 151, 77)
        else:
            color_tallo, color_hojas = (55, 126, 61), (78, 159, 73)
        pygame.draw.line(
            pantalla,
            color_tallo,
            (x, y + escalar(14)),
            (x, y - escalar(8 if marchita else 15)),
            max(1, escalar(4)),
        )
        pygame.draw.ellipse(
            pantalla,
            color_hojas,
            (
                x - escalar(18 if marchita else 17),
                y - escalar(2 if marchita else 7),
                escalar(20),
                escalar(8),
            ),
        )
        pygame.draw.ellipse(
            pantalla,
            color_hojas,
            (
                x - escalar(1 if marchita else 0),
                y - escalar(5 if marchita else 13),
                escalar(19),
                escalar(8),
            ),
        )
        if marchita:
            pygame.draw.rect(
                pantalla,
                (116, 68, 51),
                (x - escalar(5), y - escalar(1), escalar(10), escalar(8)),
            )
            pygame.draw.line(
                pantalla,
                (245, 196, 105),
                (x - escalar(9), y - escalar(17)),
                (x + escalar(9), y - escalar(2)),
                max(1, escalar(2)),
            )
        elif necesita_agua:
            self._dibujar_gota(pantalla, x + escalar(18), y - escalar(31), escala)
        else:
            color_fruto = (218, 73, 55) if variacion % 2 == 0 else (245, 180, 51)
            pygame.draw.circle(
                pantalla,
                color_fruto,
                (x, y - escalar(2)),
                max(1, escalar(7)),
            )

    def _dibujar_gota(
        self,
        pantalla: pygame.Surface,
        x: int,
        y: int,
        escala: float,
    ) -> None:
        radio = max(1, int(5 * escala))
        pygame.draw.circle(pantalla, (54, 158, 220), (x, y), radio)
        pygame.draw.polygon(
            pantalla,
            (54, 158, 220),
            (
                (x, y - radio * 2),
                (x - radio, y),
                (x + radio, y),
            ),
        )

    def _regar_planta_cercana(self) -> bool:
        """Inicia el riego animado de la planta seca más cercana al jardinero."""
        if self._indice_planta_regando is not None:
            return False

        escala = self._alto_pantalla / 540
        radio_interaccion = self.RADIO_INTERACCION * escala
        indice_cercano: int | None = None
        distancia_cercana = radio_interaccion

        for indice, (planta, (planta_x, planta_y)) in enumerate(
            zip(self._plantas, self._posiciones_plantas())
        ):
            if not planta.necesita_agua:
                continue

            distancia = self._distancia_al_jardinero(planta_x, planta_y)
            if distancia <= distancia_cercana:
                indice_cercano = indice
                distancia_cercana = distancia

        if indice_cercano is None:
            return False

        self._indice_planta_regando = indice_cercano
        self._tiempo_riego = 0.0
        return True

    def _distancia_al_jardinero(self, x: int, y: int) -> float:
        """Mide desde el punto de la planta hasta el borde más cercano del jardinero."""
        hitbox = self._jugador.hitbox
        punto_x = max(hitbox.left, min(x, hitbox.right))
        punto_y = max(hitbox.top, min(y, hitbox.bottom))
        return pygame.Vector2(x - punto_x, y - punto_y).length()


def crear_gestor_escenas(gestor_audio: GestorAudio | None = None) -> GestorEscenas:
    """Construye el gestor con el menú y el primer nivel registrados."""
    gestor = GestorEscenas()

    def volver_al_menu() -> None:
        if gestor_audio is not None:
            gestor_audio.reproducir_musica(MUSICA_HUERTA)
        gestor.cambiar_escena(ESTADO_MENU)

    def comenzar_nueva_partida() -> None:
        nivel.reiniciar()
        if gestor_audio is not None:
            gestor_audio.reproducir_musica(MUSICA_HUERTA)
        gestor.cambiar_escena(ESTADO_NIVEL_1)

    nivel = EscenaNivel1(
        volver_al_menu,
        comenzar_nueva_partida,
        gestor_audio,
    )
    gestor.agregar_escena(ESTADO_MENU, EscenaMenu(comenzar_nueva_partida))
    gestor.agregar_escena(ESTADO_NIVEL_1, nivel)
    gestor.cambiar_escena(ESTADO_MENU)
    if gestor_audio is not None:
        gestor_audio.reproducir_musica(MUSICA_HUERTA)
    return gestor
