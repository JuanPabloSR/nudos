# Nudos paso a paso

Guía interactiva de nudos con animaciones controlables. Hoy es una sola página (`nudos.html`); más adelante la idea es convertirla en app.

Las pestañas van en dos grupos.

**Pesca**
- **Palomar**: amarrar el anzuelo, con fluoro o nylon. En 3D y en dibujo.
- **Lazo de cirujano**: el lazo en la punta del bajo de fluoro. En 3D y en dibujo.
- **Uni**: anzuelo o destorcedor. Solo en 3D.
- **Clinch mejorado**: nylon a la argollita del destorcedor. En 3D y en dibujo.

**Paracord**
- **Nudo serpiente**: paracord de dos cordones para llaveros. Solo en dibujo. Referencia: https://useknots.com/paracord-knots/paracord-key-fobs/snake-knot/
- **Nudo diamante**: el remate del llavero, con lazo. Solo en 3D.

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
- Al dibujar, los puntos se separan en capas según su `z` (-1, 0, 1). Cada capa se pinta primero con un borde del color del agua y después con el color del hilo. Eso abre el hueco visual de los cruces. El ojo del anzuelo y la argolla tienen una mitad trasera y otra delantera, para que el hilo se vea "atravesándolos".
- Color: el hilo es verde (`LIME`) antes del índice `T` y naranja (`TAG`) desde `T`.
  - Palomar y cirujano: todo lo que trabajas (hilo doble y punta) va en naranja; el hilo largo en verde.
  - Clinch: naranja desde la argollita.
  - Serpiente: cada cordón tiene su color.
- `doubled(C, o)` arma el **hilo doble** a partir de una línea central `C`: dos hebras separadas ±`d`, una curva en la punta del lazo, y opcionalmente `dTip`/`tipLen` para que el lazo se abra al final. Devuelve `T` (inicio del hilo doble), `X` (fin del hilo doble, que sirve para cortar) y `work` (la punta del lazo).

### Tipos de paso (`steps[k].type`)
Cada paso tiene `geom(e)`, donde `e` va de 0 a 1 y la pantalla muestra el estado al final del paso.
- `start`: estado inicial.
- `route`: **la punta (o el lazo) recorre su camino.** El camino completo se corta por largo de arco entre dos marcadores (`truncate`). Lo que ya quedó armado no se mueve. Un círculo blanco marca la parte que se mueve.
- `fold`: doblar la punta como una bisagra (Palomar y cirujano).
- `morph`: apretar. Se interpola **por puntos de control** con etapas (`stagedPts`, `stage[i]` entre 0 y 1), así unas partes se aprietan antes que otras. Lleva `raw:true` (recibe `e` sin suavizado) y `dur` (más lento).
- `cut`: corte a 3–5 mm. El pedazo cortado cae y se desvanece.
- `static`: solo texto.
- `props`: flechas de "jala" (`arrow`) y el lapicero (`pencap`); entran y salen con un fundido.

### Nudo serpiente (dos cordones)
- `geom` devuelve `{strands: [...]}`.
- Cada punto lleva `ops` que dicen cómo se mueve al apretar el nudo 1 o el 2: a una posición fija `[k, x, y]`, o escalando hacia el centro del nudo `[k]`.
- La lista `S` guarda, para cada paso, hasta qué marcador se ve cada cordón (`a0…a3`, `b0…b3`) y qué tan apretado está cada nudo (`t1`, `t2`).
- El segundo nudo es el espejo del primero (`mir`: x+135, y→300−y).

### Nudos en 3D (cuadros PNG)
- Cada carpeta `nudo-*/` trae `amarre.gif` y `giro-360.gif`, más los mismos cuadros sueltos en `fotogramas/amarre/NNN.png` y `fotogramas/giro-360/NNN.png` (400×400, fondo transparente). Los GIF no se usan en la página porque no se pueden pausar ni arrastrar. `originales/` tiene la hoja de sprites y el JSON de donde salieron.
- Son de **Knots3D.com**: la página muestra el crédito. Solo para uso local; no subirlos a los enlaces públicos sin su permiso.
- Un nudo 3D tiene `img: {dir, n}`. Cada paso es `{type:'img', f:[desde, hasta]}`, un rango de cuadros. Con `seq:'g'` usa el giro de 360°, que siempre es el último paso. Los pasos 3D son lineales (`raw`) y su duración sale del número de cuadros (`IMG_FPS`), salvo que tengan `dur`.
- El encuadre se escribe con `V3(cx, y0, y1)`, en píxeles del cuadro de 400×400.
- Los cuadros se cargan la primera vez que se abre el nudo (`loadImgs`).
- Cirujano, Uni y Clinch en 3D terminan con el nudo flojo. El apretar va en el texto del giro, y en "Dibujo" se ve animado.
- Para ver los cuadros sin la página: `python` con Pillow sirve para armar hojas de contacto.

### Interfaz
- Pestañas agrupadas por `grp` (Pesca / Paracord). Los nudos con el mismo `tab` son versiones del mismo nudo: aparece el botón "Ver en: 3D / Dibujo" y abre la primera versión de la lista. Los `id` de los dibujos terminan en `-dibujo`.
- Lienzo fijo arriba en el celular.
- Barra para arrastrar el avance (`tau` va de 0 a n).
- Reproducir, con una pausa `HOLD` entre pasos; anterior, siguiente y repetir paso.
- Velocidad de 0,25× a 2×, repetir en bucle, y lista de pasos en la que se puede tocar cada uno.
- `#hash` para cada nudo (por ejemplo `#palomar` o `#palomar-dibujo`). La velocidad y el último nudo (`nudo-id`) se guardan en `localStorage`.
- `window.__nudos = {st, KNOTS}` sirve para depurar.

## Cómo probar

Abre `nudos.html` en el navegador. El panel de vista previa de Claude no carga las imágenes de las carpetas, así que para los nudos 3D sirve la carpeta con `python -m http.server 8731` (está en `.claude/launch.json`) y abre `http://localhost:8731/nudos.html` en Chrome. Playwright no está instalado: las hojas de contacto se arman dentro de la página copiando `#cv` a otro canvas para cada valor de `tau`.

Para revisar animaciones sin mirarlas en vivo:

```js
window.__nudos.st.tau = 3.5;
window.__nudos.st.mode = 'none';
```

Luego captura `#fig` en varios valores de `tau` (por ejemplo cada 0,25) y arma una hoja de contacto.

## Lo que aprendimos del feedback

1. Interpolar todo el hilo punto a punto entre poses era **incomprensible**: los hilos saltaban en vez de seguir su camino. Por eso existe el modelo `route`, donde la punta recorre su trayectoria. No volver a eso.
2. El paso de apretar confundía. Ahora va por etapas y más lento:
   - Clinch: primero se cierra la argolla grande, luego se juntan las vueltas.
   - Palomar: primero el lazo sube hasta el ojo, luego se cierra el nudo.
3. El hilo doble con hebras separadas (d=5) se veía enredado. Con d=3 parece una cinta de dos hebras y los cruces se leen mejor.

## Pendientes

- Palomar y cirujano todavía se pueden hacer más claros (lo dijo el usuario).
- Confirmar que los cruces del nudo serpiente coincidan con como él lo amarra. Está dibujado acostado, con la argolla a la izquierda: verde arriba, naranja abajo.
- Dibujar dos nudos nuevos a partir de videos. Gemini describió los pasos (no puedo ver YouTube; el prompt está en `prompt-gemini.md`):
  - **Corredizo de pulsera** (Paracord), https://www.youtube.com/watch?v=FbJFPGKFE-U: un cordón aparte (verde) teje 5 medios nudos planos alternados (derecha, izquierda, derecha…) sobre las dos puntas superpuestas del cordón rojo. En cada medio nudo, la punta A pasa por encima de los rojos; la punta B pasa por encima de A, por debajo de los rojos y sale por el bucle de A, de atrás hacia adelante. Para terminar se cortan las puntas a 2–3 mm y se queman.
  - **Nudo de carrete** (Pesca), https://www.youtube.com/shorts/q2z0xFVuXwc: una argolla grande con un Uni de 2 vueltas que corre sobre la línea. La argolla se dobla en doble vuelta, se pone en el tambor con el asa abierta, se jala la línea principal para ceñirla, se corta a 2–3 mm y se cierra el asa. El video no da consejos de embobinado.
- Más adelante: convertirlo en app. Aún no está decidido cómo.

## Publicación

Hay dos versiones publicadas en claude.ai:
- **Original (pública)**: https://claude.ai/artifact/VWy8EHdkxty6jRbcnx7U4c. Es la versión anterior, sin el nudo serpiente.
- **Versión nueva (privada)**: https://claude.ai/artifact/G8rT3KkU8XkfbgGmL88aVG

`nudos.html` en esta carpeta es la versión más reciente. Ninguna de las dos publicaciones tiene los nudos 3D, y no deben subirse con ellos (ver "Nudos en 3D").
