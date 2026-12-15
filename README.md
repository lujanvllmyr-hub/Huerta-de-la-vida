# Huerta de la vida

Videojuego educativo 2D desarrollado con Python y Pygame.

## Requisitos

- Python 3.10 o posterior
- Pygame

Instala Pygame con:

```bash
python -m pip install pygame
```

## Inicio

Desde la carpeta raíz del repositorio, ejecuta:

```bash
python -m src.main
```

En VS Code, también puedes elegir **Terminal > Run Task... > Iniciar Huerta de la vida**.

## Controles

El menú de inicio también muestra las instrucciones y el objetivo de la partida.

- **Enter**: comenzar desde el menú.
- **Flechas** o **W, A, S, D**: mover al jardinero.
- **E**: regar la planta seca o recuperar la planta marchita más cercana.
- **F**: rociar jabón potásico para transformar las plagas verdes cercanas en mariposas.

## Cómo cuidar la huerta

Mantente atento a las plagas: se acercan a las plantas y, si llegan hasta una,
la dejan marchita. Acércate y usa **F** para transformar en mariposas las plagas
verdes dentro del alcance; el jabón no afecta a las mariposas. El espantapájaros
ahuyenta a los pájaros para mantenerlos lejos de los cultivos. Usa **E** junto a
una planta seca o marchita para ayudarla a recuperarse. La huerta tiene seis filas
de cultivos. Las mariposas vuelan ocho segundos y luego salen por los laterales.
Las plagas usan una máquina de estados: patrullan hasta detectar al jugador a
300 píxeles o menos, y regresan a patrulla si se aleja a más de 300 píxeles.
Durante la persecución, siguen buscando plantas para atacar cuando están al alcance.
Atacan al jugador a 50 píxeles o menos si el cooldown terminó; cada ataque crea
una caja de ataque y activa una espera de dos segundos.
Al transformar una plaga en mariposa se emite una ráfaga de 15 partículas desde
el centro de su hitbox; el emisor las reutiliza desde un pool fijo de 100.
Cuando las 30 plantas estén sanas al mismo tiempo, comenzará la celebración:
el cielo se nublará, lloverá y los cultivos crecerán. En la pantalla final, pulsa
**M** o el botón **Menú** para volver al menú; pulsa **R** o el botón **Reiniciar**
para comenzar de nuevo con cero plantas cuidadas. El mensaje final recuerda que
cuidar las plantas es cuidar la vida.

Al completar un riego, transformar plagas en mariposas y activar la lluvia final,
aparece una enseñanza destacada sobre la luz solar, la protección del huerto y la lluvia.

## Audio

La música de la huerta acompaña el menú y la partida en bucle; al completar el
cuidado de todos los cultivos cambia a la nueva melodía festiva, acompañada por
truenos y lluvia. Los efectos de riego, insectos y pájaros se reproducen por
separado y pueden superponerse. Los archivos WAV se encuentran en `src/assets/audio/`.
Los efectos se precargan en memoria al inicializar `GestorAudio` para evitar
cargar archivos desde disco al reproducirlos.

Las pistas de música se descargaron de OpenGameArt y están publicadas bajo
CC0: [Happy Adventure (Loop), TinyWorlds](https://opengameart.org/content/happy-adventure-loop)
y [happy end music, Igor Gundarev](https://opengameart.org/content/happy-end-music).
Los efectos de riego, insectos, pájaros y lluvia se sintetizaron para este juego.

Las rutas de recursos se resuelven desde `src/assets` durante el desarrollo y
desde la carpeta de extracción de PyInstaller al ejecutar un archivo `--onefile`.
El archivo de especificación incluye `src/assets` en el directorio `assets` del
paquete.
