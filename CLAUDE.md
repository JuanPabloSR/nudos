# Nudos paso a paso

Guía interactiva de nudos con animaciones controlables. Hoy es una sola página (`nudos.html`); más adelante la idea es convertirla en app.

Las pestañas van en dos grupos.

**Pesca**
- **Palomar**: amarrar el anzuelo, con fluoro o nylon. Solo en 3D.
- **Lazo de cirujano**: el lazo en la punta del bajo de fluoro. Solo en 3D.
- **Uni**: anzuelo o destorcedor. Solo en 3D.
- **Clinch mejorado**: nylon a la argollita del destorcedor. Solo en 3D.
- **Pescador**, **Pescador doble** y **Pescador triple**: para unir dos hilos. Solo en 3D.
- **Nudo de carrete**: la línea al tambor del carrete (el clásico de Knots3D: nudo simple alrededor del hilo más un tope). Solo en 3D.

**Paracord**
- **Nudo serpiente**: paracord de dos cordones para llaveros. En 3D propio (abre primero) y en dibujo. Referencia: https://useknots.com/paracord-knots/paracord-key-fobs/snake-knot/
- **Nudo diamante**: el remate del llavero, con lazo. Solo en 3D.
- **Corredizo de pulsera**: un cordón aparte (verde) teje 5 medios nudos alternados sobre las dos puntas de la pulsera (naranja). Solo en dibujo. Video: https://www.youtube.com/watch?v=FbJFPGKFE-U

Decisión del usuario: los nudos que tienen 3D no llevan dibujo. El dibujo es solo para los que no se consiguen en 3D. Los dibujos de Palomar, cirujano y Clinch se quitaron; están en el historial de git (commit `d9f9b2c`), igual que el anzuelo y el destorcedor dibujados. Las funciones de ayuda del hilo doble (`doubled`, `fold`, `routeDbl`) siguen en el código, sin uso por ahora.

## Cómo trabajar conmigo

- Todo en español (Colombia), tuteando. Los textos de la página van en el mismo tono.
- Antes del código, explícame la idea y el porqué de cada decisión.
- Las soluciones deben ser proporcionadas al problema: nada de reescrituras grandes si basta un ajuste.
- Después de cambiar una animación, revísala con capturas (ver "Cómo probar") antes de darla por buena.

## Cómo está hecho

Un solo archivo HTML con CSS y JS en línea, dibujado en `<canvas>` 2D. No tiene dependencias, salvo las fuentes de Google (Barlow y Barlow Condensed).

### Geometría
- El espacio lógico mide 400×300. Cada nudo tiene un `view: [x, y, w, h]` que encuadra la zona útil; así el nudo se ve más grande en el celular.
- Una cuerda es una lista de puntos de control `[x, y, z, marcador]`.
  - `z` indica el cruce: `1` = pasa por encima, `-1` = por debajo, `0` = normal.
  - El `marcador` es un texto opcional, por ejemplo `'e1'`, `'T'` o `'X'`.
- `densef(pts)` aplica Catmull-Rom con un número **fijo** de puntos por segmento (`KS`). Así, dos formas hechas con los mismos puntos de control quedan alineadas punto a punto, y se puede pasar de una a otra.
- Al dibujar, los puntos se separan en capas según su `z` (-1, 0, 1) y se pintan en ese orden como un tubo (`tubeLayer`: canto oscuro, tono medio, cara y brillo). La capa de encima le hace sombra a la de abajo (`source-atop` sobre un lienzo transparente; el agua se pinta al final por detrás). El paracord es más grueso (7,2) y lleva textura de trenza.
- Color: el hilo es verde (`LIME`) antes del índice `T` y naranja (`TAG`) desde `T`.
  - Serpiente y corredizo: cada cordón tiene su color (`T` = 0 o 1e9).

### Tipos de paso (`steps[k].type`)
Cada paso tiene `geom(e)`, donde `e` va de 0 a 1 y la pantalla muestra el estado al final del paso.
- `start`: estado inicial.
- `route`: **la punta (o el lazo) recorre su camino.** El camino completo se corta por largo de arco entre dos marcadores (`truncate`). Lo que ya quedó armado no se mueve. Un círculo blanco marca la parte que se mueve.
- `fold`: doblar la punta como una bisagra (lo usaban Palomar y cirujano dibujados).
- `morph`: apretar. Se interpola **por puntos de control** con etapas (`stagedPts`, `stage[i]` entre 0 y 1), así unas partes se aprietan antes que otras. Lleva `raw:true` (recibe `e` sin suavizado) y `dur` (más lento).
- `cut`: corte a 3–5 mm. El pedazo cortado cae y se desvanece.
- `static`: solo texto.
- `props`: flechas de "jala" (`arrow`) y el lapicero (`pencap`); entran y salen con un fundido.

### Nudo serpiente (dos cordones)
- `geom` devuelve `{strands: [...]}`.
- Cada punto lleva `ops` que dicen cómo se mueve al apretar el nudo 1 o el 2: a una posición fija `[k, x, y]`, o escalando hacia el centro del nudo `[k]`.
- La lista `S` guarda, para cada paso, hasta qué marcador se ve cada cordón (`a0…a3`, `b0…b3`) y qué tan apretado está cada nudo (`t1`, `t2`).
- El segundo nudo es el espejo del primero (`mir`: x+135, y→300−y).

### Corredizo de pulsera
- Usa `{strands}` como la serpiente: las dos puntas naranjas fijas y el cordón verde partido en dos mitades que salen del centro, por detrás de la pulsera. A siempre pasa por encima de la pulsera y B por debajo, saliendo por el bucle de A.
- Cada medio nudo se escribe en coordenadas de su banda (`fr(k, …)`: u hacia el lado donde empieza A, v hacia abajo); el siguiente es su espejo, una banda más abajo. Los marcadores `a0…a5` y `b0…b5` cierran cada medio nudo; `X` marca dónde empieza la cola.
- Apretar: el nudo se cierra hacia el centro (`tf`), de arriba hacia abajo por etapas, y las colas se trasladan sin encogerse. El corte deja 4 unidades de cola.

### Nudos en 3D (cuadros PNG)
- Cada carpeta `nudo-*/` trae `amarre.gif` y `giro-360.gif`, más los mismos cuadros sueltos en `fotogramas/amarre/NNN.png` y `fotogramas/giro-360/NNN.png` (400×400, fondo transparente). Los GIF no se usan en la página porque no se pueden pausar ni arrastrar. `originales/` tiene la hoja de sprites y el JSON de donde salieron.
- Son de **Knots3D.com**: la página muestra el crédito. Se publican en GitHub Pages con el crédito, porque el proyecto es para uso personal; el README dice que se retiran si lo piden.
- Un nudo 3D tiene `img: {dir, n}`. Cada paso es `{type:'img', f:[desde, hasta]}`, un rango de cuadros. Con `seq:'g'` usa el giro de 360°, que siempre es el último paso. Los pasos 3D son lineales (`raw`) y su duración sale del número de cuadros (`IMG_FPS`), salvo que tengan `dur`.
- El encuadre se escribe con `V3(cx, y0, y1)`, en píxeles del cuadro de 400×400.
- Los cuadros se cargan la primera vez que se abre el nudo (`loadImgs`).
- Cirujano, Uni y Clinch en 3D terminan con el nudo flojo. El apretar va en el texto del giro, y en "Dibujo" se ve animado.
- Para ver los cuadros sin la página: `python .claude/cuadros.py nudo-carrete` arma la hoja de contacto, y `python .claude/zoomcuadros.py` amplía una zona de cuadros escogidos.
- **3D propio** (para los que Knots3D no tiene): la geometría se escribe en Python en `.claude/escenas/<nudo>.py` (mismo modelo que los dibujos: puntos de control, `route` por marcadores y apretado por etapas, ahora con `z` real) y sale un JSON de escena. `python .claude/render3d/render.py escena.json nudo-x/fotogramas` lo pinta con Three.js en Chrome headless (Three.js solo vive en `.claude/render3d/`; la página no lo carga). Esos nudos llevan `own:true`, que cambia el crédito a "Animación 3D hecha para esta guía". La serpiente se armó sobre las fotos paso a paso de useknots.com.
- Para agregar otro nudo de Knots3D: `python .claude/k3d.py <slug> <carpeta>` (por ejemplo `double-fishermans-knot nudo-pescador-doble`). Baja la hoja de sprites y saca los cuadros en el orden de la animación, pegados en `(200 − regX, 200 − regY)`. Su página exige cabeceras de navegador; el script ya las manda.

### Interfaz
- Pestañas agrupadas por `grp` (Pesca / Paracord). Los nudos con el mismo `tab` son versiones del mismo nudo: aparece el botón "Ver en: 3D / Dibujo" y abre la primera versión de la lista. Los `id` de los dibujos terminan en `-dibujo`.
- Lienzo fijo arriba en el celular.
- Barra para arrastrar el avance (`tau` va de 0 a n).
- Reproducir, con una pausa `HOLD` entre pasos; anterior, siguiente y repetir paso.
- Velocidad de 0,25× a 2×, repetir en bucle, y lista de pasos en la que se puede tocar cada uno.
- `#hash` para cada nudo (por ejemplo `#palomar` o `#palomar-dibujo`). La velocidad y el último nudo (`nudo-id`) se guardan en `localStorage`.
- `window.__nudos = {st, KNOTS, draw}` sirve para depurar.

## Cómo probar

Abre `nudos.html` en el navegador. El panel de vista previa de Claude no carga las imágenes de las carpetas, así que para los nudos 3D sirve la carpeta con `python -m http.server 8731` (está en `.claude/launch.json`) y abre `http://localhost:8731/nudos.html` en Chrome. Playwright no está instalado: las hojas de contacto se arman dentro de la página copiando `#cv` a otro canvas para cada valor de `tau`.

Para revisar animaciones sin mirarlas en vivo:

```js
window.__nudos.st.tau = 3.5;
window.__nudos.st.mode = 'none';
```

Luego captura `#fig` en varios valores de `tau` (por ejemplo cada 0,25) y arma una hoja de contacto.

Atajo sin abrir el navegador: con el servidor arriba, `sh .claude/shot.sh corredizo cor.png 0.5 4` deja la hoja en `.claude/capturas/` (nudo, archivo, paso de `tau`, columnas). Usa Chrome headless con `.claude/hoja.html`, que llama a `__nudos.draw()` directamente, porque en headless no corre `requestAnimationFrame`.

## Lo que aprendimos del feedback

1. Interpolar todo el hilo punto a punto entre poses era **incomprensible**: los hilos saltaban en vez de seguir su camino. Por eso existe el modelo `route`, donde la punta recorre su trayectoria. No volver a eso.
2. El paso de apretar confundía. Ahora va por etapas y más lento:
   - Clinch: primero se cierra la argolla grande, luego se juntan las vueltas.
   - Palomar: primero el lazo sube hasta el ojo, luego se cierra el nudo.
3. El hilo doble con hebras separadas (d=5) se veía enredado. Con d=3 parece una cinta de dos hebras y los cruces se leen mejor.

## Pendientes

- Confirmar que los cruces del nudo serpiente coincidan con como él lo amarra. Está dibujado acostado, con la argolla a la izquierda: verde arriba, naranja abajo.
- Nudo diamante con el accesorio de MakerWorld (https://makerworld.com/es/models/856982): la página bloquea la lectura automática; hace falta que el usuario pase fotos o un video de cómo se usa.
- Dibujar el nudo de carrete a partir del video. Gemini describió los pasos (no puedo ver YouTube; el prompt está en `prompt-gemini.md`):
  - **Nudo de carrete, versión del video** (ya está el clásico en 3D) (Pesca), https://www.youtube.com/shorts/q2z0xFVuXwc: una argolla grande con un Uni de 2 vueltas que corre sobre la línea. La argolla se dobla en doble vuelta, se pone en el tambor con el asa abierta, se jala la línea principal para ceñirla, se corta a 2–3 mm y se cierra el asa. El video no da consejos de embobinado.
- Más adelante: convertirlo en app. Aún no está decidido cómo.

## Publicación

- **Sitio**: https://juanpablosr.github.io/nudos/, publicado desde el repo https://github.com/JuanPabloSR/nudos (rama `main`, carpeta `/`). Hacer push a `main` es desplegar, así que solo se sube cuando el usuario lo pida. Incluye los nudos 3D, con el crédito a Knots3D.com.
- `index.html` solo redirige a `nudos.html` y conserva el `#hash`.

Versiones anteriores en claude.ai, sin los nudos 3D:
- **Original (pública)**: https://claude.ai/artifact/VWy8EHdkxty6jRbcnx7U4c. No tiene el nudo serpiente.
- **Versión nueva (privada)**: https://claude.ai/artifact/G8rT3KkU8XkfbgGmL88aVG
