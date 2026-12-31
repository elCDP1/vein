# Interfaz de Vein

Bocetos y reglas para la interfaz de terminal. La base técnica es `pkg/tui`
sobre `pkg/terminal` (`docs/ARQUITECTURA.md`). Las reglas de construcción están
en `.agents/skills/vein-ui/SKILL.md`.

## Identidad visual

- Sencilla y bonita: el texto manda; los adornos son discretos.
- Se descubre sola: la paleta de comandos y la barra inferior siempre dicen
  qué se puede hacer ahora.
- Sin memorizar atajos: toda acción importante aparece en pantalla (barra,
  paleta o panel), y el atajo se muestra a su lado cuando existe.
- Adaptada al ancho: funciona desde 40 columnas.

## Pantalla principal (v0.1)

```
  archivo.txt  ● modificado                                         3:14
┌──────────────────────────────────────────────────────────────────────┐
│ 1  # Notas                                                           │
│ 2                                                                   │
│ 3  Editar es escribir, borrar y mover el cursor.                    │
│ 4  Guardar con Ctrl+S, salir con Ctrl+Q.                            │
│ 5▏                                                                  │
│ 6                                                                   │
│ 7                                                                   │
└──────────────────────────────────────────────────────────────────────┘
 Ctrl+S Guardar   Ctrl+Z Deshacer   Ctrl+Y Rehacer   Ctrl+Q Salir
```

- Línea superior: nombre del archivo, marca `● modificado` solo si hay cambios
  sin guardar, y línea:columna a la derecha.
- Zona central: texto con número de línea tenue y margen limpio.
- Línea inferior: teclas útiles para el estado actual (editar, confirmar
  guardado, aviso de cambios). No teclas que no hacen nada ahora.

## Barra inferior contextual (v0.2)

```
 Editar         Ctrl+S Guardar   Ctrl+F Buscar   Ctrl+P Comandos   Ctrl+Q Salir
```

En la paleta cambia a:

```
 Paleta         ↑↓ Elegir   Enter Ejecutar   Esc Cerrar
```

En un diálogo de confirmación:

```
 ¿Guardar cambios?     S Sí   N No   Esc Cancelar
```

Regla: las tres primeras pistas son las acciones más probables del estado
actual. Si no cabe todo, se acorta por la derecha; nunca se parte una pista.

## Paleta de comandos (v0.2, función principal)

```
┌  Comandos ──────────────────────────────────────────────────────────┐
│ > guar                                                             │
├────────────────────────────────────────────────────────────────────┤
│   Guardar archivo                                   Ctrl+S         │
│   Guardar como…                                                    │
│   Guardar todo                                                     │
└────────────────────────────────────────────────────────────────────┘
 ↑↓ Elegir   Enter Ejecutar   Esc Cerrar
```

- Es la forma principal de usar Vein: comandos, abrir archivo, ajustes, temas,
  terminal y ayuda salen de aquí. `Ctrl+P` la abre en cualquier estado.
- Búsqueda difusa (`pkg/fuzzy`) sobre el nombre y las palabras clave.
- Cada fila muestra la acción y, a la derecha, el atajo si tiene.
- La lista se filtra al escribir; `↑↓` mueven, `Enter` ejecuta, `Esc` cierra.
- Si no hay resultados: mensaje claro en la misma caja, sin cerrar la paleta.
- Ancho máximo: 60 columnas o el ancho de la terminal menos 4.

## Resaltado de sintaxis (v0.3)

```
  main.c   [C]  ● modificado                                        12:5
┌──────────────────────────────────────────────────────────────────────┐
│  1  #include <stdio.h>                                               │
│  2                                                                   │
│  3  int main(void) {                                                 │
│  4      printf("hola\n");                                           │
│  5      return 0;                                                    │
│  6  }                                                                │
│                                                                      │
└──────────────────────────────────────────────────────────────────────┘
 Ctrl+S Guardar   Ctrl+F Buscar   Ctrl+P Comandos   Ctrl+T Terminal
```

- El nombre del lenguaje siempre visible en la barra de estado, entre
  corchetes (`[C]`, `[Python]`, `[Blood]`, `[Rattle]`, `[Markdown]`…). No se
  depende solo del color.
- Cada lenguaje tiene una paleta propia muy distinguible: palabras clave,
  cadenas, comentarios, números, funciones y tipos usan colores distintos entre
  sí.
- El color de acento del lenguaje activo se usa como marca en la barra de
  estado (por ejemplo, el borde o el bloque `[C]`).
- Legible con truecolor y con 256 colores: si el terminal no tiene truecolor,
  se usa la versión de 256 colores de la misma paleta, sin perder contraste.
- Los colores se leen de un archivo TOML (`~/.config/vein/colores.toml` o
  similar, a fijar al implementar). Cambiar el archivo y recargar (o reiniciar)
  aplica los colores; no hace falta recompilar.

```
# Ejemplo de colores.toml (borrador)
[interfaz]
fondo = "#101014"
texto = "#e6e6f0"
acento = "#ff4d6d"

[Lenguaje.C]
palabra_clave = "#ff79c6"
cadena = "#f1fa8c"
comentario = "#6272a4"
numero = "#bd93f9"
tipo = "#8be9fd"
```

- Regla de cobertura de lenguajes (ver `docs/ARQUITECTURA.md`): C, C++, Java,
  Rust, Python, JavaScript, Blood, Rattle (`.rt`), YAML, TOML, JSON, Markdown
  y shell.

## Selector de temas (v0.3)

```
┌  Temas ────────────────────────────────────────────────────────────┐
│ >                                                                  │
├───────────────────────────────┬────────────────────────────────────┤
│   › Sangre (oscuro)           │  1  # Título                       │
│     Noche                     │  2  texto normal                   │
│     Papel (claro)             │  3  // comentario                  │
│     Hyprland                  │  4  "cadena"  123                  │
│     Automático                │                                    │
│                               │  fondo   texto   acento   error    │
└───────────────────────────────┴────────────────────────────────────┘
 ↑↓ Elegir   Enter Aplicar   Tab Previsualizar   Esc Cancelar
```

- La vista previa de la derecha usa el tema resaltado, en vivo, sin guardar.
- `Enter` aplica y guarda la elección; `Esc` vuelve al tema anterior.
- "Hyprland" solo aparece en Linux cuando hay datos de Hyprland; si no, se
  explica en una línea y no se rompe nada.

## Panel de terminal (v0.4)

```
  archivo.txt  [Blood]  ● modificado                                12:5
┌────────────────────────────────────┬─────────────────────────────────┐
│  1  pub fn main() -> u8 {          │  ~/proyectos/vein $ ls          │
│  2      let x = 1                  │  docs  README.md  main.blood    │
│  3      return 0                   │  ~/proyectos/vein $ █           │
│  4  }                              │                                 │
│                                    │                                 │
└────────────────────────────────────┴─────────────────────────────────┘
 Ctrl+T Salir del panel   Ctrl+S Guardar archivo   Ctrl+P Comandos
```

- Se abre y se cierra con `Ctrl+T` o desde la paleta ("Abrir terminal" /
  "Cerrar terminal"). No hay que escribir comandos ni cambiar de modo.
- Con el panel enfocado, **todas las teclas van a la shell**, salvo la tecla
  para salir del panel (`Ctrl+T`). `Esc` va a la shell.
- Usa la shell de `$SHELL`; si no existe, `/bin/sh` con aviso en una línea.
- La barra inferior cambia a las teclas del panel (salir del panel, guardar el
  archivo, paleta) para que se vea cómo salir sin memorizar nada.
- En terminales estrechas (menos de 80 columnas), el panel se muestra debajo
  del editor en vez de a la derecha, con la misma tecla para salir.
- El panel no se cierra al pulsar `Esc`; solo `Ctrl+T` o el comando de la
  paleta.

## Reglas de color

- Un tema define: fondo, texto, texto tenue, acento, selección, borde, borde
  con foco, aviso, error y los tonos de sintaxis (si existen).
- Contraste mínimo cómodo texto/fondo (objetivo WCAG AA, 4.5:1). No usar
  colores crudos de 16 colores para todo si el terminal soporta 256/true color;
  degradar con `std.sys.ColorDepth` (`ui.tokens.Theme` + `tui.Theme`).
- El acento se usa poco: foco, selección, marca de modificado y acento del
  lenguaje en la barra. El error solo para errores reales; no como decoración.
- El texto del archivo nunca usa color de acento para todo el fondo.
- Los colores vienen de los tokens de tema (`ui.tokens` / `tui.Theme`) o del
  TOML de colores; nunca valores sueltos en el código.
- Respetar el fondo del terminal cuando el tema es "Automático" (sin pintar
  celdas de más).
- En sintaxis: cada lenguaje tiene su paleta por defecto; el color no es la
  única señal del lenguaje (el nombre siempre está visible).

## Reglas de atajos

- Base de `micro` y comunes a editores: `Ctrl+S` guardar, `Ctrl+Q` salir,
  `Ctrl+Z` deshacer, `Ctrl+Y` rehacer, `Ctrl+F` buscar, `Ctrl+P` paleta,
  `Ctrl+T` panel de terminal, flechas / `Inicio` / `Fin` / `Re Pág` /
  `Av Pág`.
- `Ctrl+T` se propone porque no choca con los atajos base de Vein ni con el
  control de flujo del terminal (`Ctrl+S`/`Ctrl+Q`). Si en el futuro las
  pestañas lo necesitan, se cambia y queda siempre en la paleta.
- `Esc` cierra la capa de arriba (diálogo, paleta, selector), nunca cierra el
  editor con cambios sin guardar. Dentro del panel de terminal, `Esc` va a la
  shell.
- Todo atajo tiene una acción visible en la barra o en la paleta.
- Nada de combinaciones raras: si una acción necesita una tecla nueva, primero
  debe estar en la paleta.
- No se pisa un atajo del terminal que no se pueda recuperar.

## Terminales pequeñas

- Mínimo soportado: 40 columnas × 10 filas. Por debajo se avisa y se muestra
  el editor en modo básico (sin adornos), sin perder datos.
- Menos de 60 columnas: se ocultan números de línea y se acorta la barra de
  estado (solo nombre, lenguaje si cabe y posición); la barra de ayuda muestra
  menos pistas.
- Menos de 30 filas: no cambia el diseño; solo se reduce el área de texto.
- Menos de 80 columnas: el panel de terminal va debajo del editor (no al lado).
- La paleta y el selector nunca superan el ancho ni el alto disponibles; si no
  caben las dos columnas del selector, se muestra solo la lista con una tira
  de muestra debajo.
- Al cambiar el tamaño de la terminal (redimensionar), el diseño se recompone
  sin reiniciar y conserva cursor y desplazamiento; el panel de terminal
  recibe el nuevo tamaño.
- Todo texto externo (nombre de archivo, líneas, salida de la shell) pasa por
  `terminal.sanitize` o `v.text_untrusted`.
