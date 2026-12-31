# Ideas de Vein

Catálogo de ideas para después de v0.1. Cada una necesita aprobación del
usuario y una rama propia (`WORKFLOW.md`). Las versiones son propuestas.

Utilidad: cuánto ayuda en el uso diario (alta / media / baja).
Dificultad: esfuerzo de implementación en Blood (baja / media / alta).

## Qué ya ofrece micro

Revisado antes de proponer ideas, para no presentar como original algo que
`micro` o sus plugins ya tienen:

- **Barra de comandos:** `Ctrl-E`, con autocompletado (no búsqueda difusa).
- **Paleta de comandos difusa:** la da el plugin `palettero` (Ctrl-Espacio),
  no viene en `micro` base.
- **Resaltado de sintaxis:** `micro` ya trae resaltado para 130+ lenguajes y
  temas de 16/256/true color. No es original; Vein lo hará a su manera (paleta
  propia por lenguaje, acento en la barra, colores en TOML).
- **Temas de color:** se cambian con `change colorscheme`. Plugins externos:
  `colorswitcher` (ciclar), `autotheme` (por tipo de archivo), `colorshuffle`,
  `colorgen`. No hay panel visual con vista previa.
- **Ayuda de teclas:** `keymenu` (`Alt-g`) muestra una barra estilo nano, pero
  es fija, no cambia según lo que haces.
- **Diff:** `diffgutter` y el plugin `diff` muestran cambios respecto al
  último commit de Git; no hay vista de cambios sin guardar respecto al disco.
- **Deshacer:** deshacer/rehacer lineal, opcionalmente persistente
  (`saveundo`); no hay línea de tiempo navegable.
- **Inicio / recientes:** no tiene pantalla de inicio; no hay archivos
  recientes de serie (la respuesta oficial es que puede hacerse con un plugin
  externo).
- **Sin distracciones:** no tiene modo dedicado de serie.
- **Terminal integrado:** no tiene panel de terminal dentro del editor.
- **Otras:** ratón completo, portapapeles del sistema, macros, linter,
  autoguardado, scrollbar, `savecursor`; plugins como `fzf`, `snippets`,
  `editorconfig`, `bookmark`, `wc`.
- **No se encontró** nada de sincronizar el tema con los colores del escritorio
  (Hyprland) en `micro` ni en su lista de plugins.

## Ideas propuestas

| # | Idea | Ya en micro | Utilidad | Dificultad | Versión |
|---|---|---|---|---|---|
| 1 | **Paleta de comandos con búsqueda difusa** (función principal) | No en base (sí plugin `palettero`) | Alta | Media | v0.2 |
| 2 | Panel visual de ajustes y temas con vista previa en vivo | No (solo `colorscheme` y plugins de ciclar) | Alta | Media | v0.3 |
| 3 | Temas que sigan los colores de Hyprland | No | Media | Media (capa Linux) | v0.4 |
| 4 | Ver cambios sin guardar respecto al disco | No (el diff de micro es contra Git) | Alta | Media | v0.3 |
| 5 | Historial de deshacer como línea de tiempo navegable | No (deshacer lineal) | Media | Alta | v0.5 |
| 6 | Barra inferior con ayudas según lo que estás haciendo | Parcial (`keymenu` fijo) | Alta | Baja | v0.1 base; v0.2 contextual |
| 7 | Pantalla de inicio con archivos recientes | No | Media | Baja | v0.2 |
| 8 | Modo sin distracciones | No | Media | Baja | v0.2 |
| 9 | Resaltado de sintaxis con paleta por lenguaje | Sí, 130+ lenguajes | Alta | Media | v0.3 |
| 10 | Panel de terminal integrado | No | Alta | Media (parte en Linux) | v0.4 |

Detalle de las ideas nuevas:

### 9. Resaltado de sintaxis (v0.3)

- Lenguajes pedidos: C, C++, Java, Rust, Python, JavaScript, Blood, Rattle
  (`.rt`), YAML, TOML, JSON, Markdown y shell.
- **Paleta por defecto muy distinguible para cada lenguaje.** No basta con
  tonos genéricos: cada lenguaje tiene su propia paleta (fondo de resaltado,
  palabras clave, cadenas, comentarios, números) con colores que se distinguen
  entre sí.
- **Color de acento en la barra de estado:** el acento del lenguaje activo se
  usa como marca en la barra de estado.
- **Colores configurables en un archivo TOML, sin recompilar.** El usuario
  puede cambiar los colores de cada lenguaje y de la interfaz.
- **Legible con truecolor y con 256 colores:** degradar la paleta según
  `ColorDepth`; no depender de que el terminal tenga truecolor.
- **El nombre del lenguaje siempre visible** (en la barra de estado), sin
  depender solo del color.
- **Cobertura actual de `pkg/syntax` (Blood 0.0.28):** cubre Blood, Rust,
  Python, JavaScript (comparte lexer con TypeScript), shell, JSON, C, y
  YAML/TOML (comparten el lexer de configuración). C++ se mapea al lexer de C
  (no tiene lexer propio). Faltan: Java, Rattle (`.rt`) y Markdown; habría que
  escribir sus lexers o adaptar uno existente. Detalle en
  `docs/ARQUITECTURA.md`.
- Dificultad: media (los lexers que faltan cuestan; los existentes se
  reutilizan).

### 10. Panel de terminal integrado (v0.4)

- Se abre y se cierra con una tecla y desde la paleta, sin escribir comandos
  ni usar modos.
- Tecla propuesta: **`Ctrl+T`**. No choca con los atajos base de Vein
  (`Ctrl+S`, `Ctrl+Q`, `Ctrl+Z`, `Ctrl+Y`, `Ctrl+F`, `Ctrl+P`), ni con el
  control de flujo del terminal (`Ctrl+S`/`Ctrl+Q`). La paleta también ofrece
  "Abrir terminal" y "Cerrar terminal".
- **Con el panel enfocado, las teclas van a la shell**, salvo la tecla de
  salir/alternar el panel. `Esc` pasa a la shell (lo necesitan muchos
  programas); `Ctrl+T` alterna el panel.
- **Usa mi shell (`$SHELL`)**, en el directorio del archivo abierto (si se
  puede); si `$SHELL` no está, cae a `/bin/sh` y avisa.
- **Verificado:** `pkg/pty` (Linux/macOS: `pty.c`; Windows: ConPTY, fuera de
  alcance) y `pkg/vt` (emulador VT500/xterm en Blood puro, sin FFI).
- **Reparto:** la interfaz y la lógica del panel van en `main`; la parte
  dependiente de Linux (spawn con `pty.c`, señales, tamaño real) va en la
  rama `linux`.
- Dificultad: media (parte de Linux y pruebas con terminal real).

## Resto de ideas propuestas

1. **Paleta de comandos (v0.2, función principal).** Escribes y encuentras
   cualquier comando, archivo abierto o ajuste. Usa `pkg/fuzzy` y
   `tui.filter_commands`. Es la forma principal de descubrir todo en Vein, no
   un extra; sustituye al `Ctrl-E` de micro como centro de la interfaz.
2. **Panel de ajustes y temas.** Lista visible de opciones y temas; al pasar por
   un tema se ve en la propia pantalla antes de aceptarlo. No hace falta editar
   JSON a mano.
3. **Tema de Hyprland.** Leer la paleta activa de Hyprland (config/plantilla de
   colores) y derivar un tema de Vein. Va en la capa Linux (`linux`).
4. **Diff sin guardar.** Vista lado a lado o en línea con los cambios que
   separan el búfer del archivo en disco. Usa `pkg/diff` (`compare`/`diff_lines`).
   No depende de Git.
5. **Línea de tiempo de deshacer.** Ver los pasos de edición, moverse entre
   ellos y previsualizar antes de volver. Más complejo que deshacer lineal.
6. **Barra de ayuda contextual.** En v0.1 muestra las teclas del modo actual
   (editar, confirmar, guardar). En v0.2 cambia con el foco (paleta, panel,
   búsqueda) y con lo que se puede hacer en ese momento.
7. **Inicio con recientes.** Al abrir sin archivo: lista de recientes y accesos
   ("abrir archivo", "nuevo archivo", "último archivo"), con teclado y ratón.
8. **Sin distracciones.** Oculta barra de estado y adornos; deja solo el texto y
   una señal mínima para salir. Se activa y se quita con una tecla visible.

## Ideas adicionales

| # | Idea | Notas | Utilidad | Dificultad | Versión |
|---|---|---|---|---|---|
| 11 | Abrir archivo rápido (búsqueda difusa de archivos) | Dentro de la paleta; `pkg/fuzzy` + `pkg/walk` | Alta | Media | v0.2 |
| 12 | Buscar y reemplazar con resaltado en vivo | También desde la paleta | Alta | Media | v0.2 |
| 13 | Aviso de cambio en disco y recarga | Si el archivo cambió fuera; preguntar antes de pisar | Alta | Baja | v0.2 |
| 14 | Selección con teclado y ratón | Ratón y portapapeles del sistema | Alta | Media | v0.3 |
| 15 | Pestañas y archivos recientes en la barra | Abrir varios archivos | Alta | Media | v0.3 |
| 16 | Ajuste de línea suave y números de línea conmutables | Opciones simples en panel | Media | Baja | v0.3 |
| 17 | Detección de fin de línea (LF/CRLF) y codificación | Mostrar y conservar al guardar | Media | Baja | v0.2 |
| 18 | Recuperación tras cierre inesperado | Copia temporal periódica; ofrecer restaurar | Media | Media | v0.4 |
| 19 | Galería de temas con vista previa | Parte del panel de temas; útil para compartir temas | Media | Baja | v0.3 |
| 20 | Sangría automática y cierre de paréntesis | Como plugins de micro, pero discreto y conmutable | Media | Baja | v0.4 |
| 21 | Ayuda integrada navegable | Página de teclas y comandos sin salir del editor | Media | Baja | v0.2 |
| 22 | Temas claros y oscuros con detección del terminal | Cambia con el fondo del terminal | Media | Baja | v0.3 |

## Descartadas por ahora

- **Emular a Vim / modos:** va contra "sencillo como micro".
- **Sistema de plugins propio:** mucha complejidad y dependencias; primero el
  núcleo.
- **LSP y autocompletado inteligente:** útil, pero lejos de la v0.1 y muy
  costoso; revisar en el futuro.
