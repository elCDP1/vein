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
- **Temas de color:** 16/256/true color; se cambian con `change colorscheme`.
  Plugins externos: `colorswitcher` (ciclar), `autotheme` (por tipo de
  archivo), `colorshuffle`, `colorgen`. No hay panel visual con vista previa.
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
- **Otras:** resaltado para 130+ lenguajes, ratón completo, portapapeles del
  sistema, plegado/autocompletado simple, macros, linter, autoguardado,
  scrollbar, `savecursor`; plugins como `fzf`, `snippets`, `editorconfig`,
  `bookmark`, `wc`.
- **No se encontró** nada de sincronizar el tema con los colores del escritorio
  (Hyprland) en `micro` ni en su lista de plugins.

## Ideas propuestas

| # | Idea | Ya en micro | Utilidad | Dificultad | Versión |
|---|---|---|---|---|---|
| 1 | Paleta de comandos con búsqueda difusa | No en base (sí plugin `palettero`) | Alta | Media | v0.2 |
| 2 | Panel visual de ajustes y temas con vista previa en vivo | No (solo `colorscheme` y plugins de ciclar) | Alta | Media | v0.3 |
| 3 | Temas que sigan los colores de Hyprland | No | Media | Media (capa Linux) | v0.4 |
| 4 | Ver cambios sin guardar respecto al disco | No (el diff de micro es contra Git) | Alta | Media | v0.3 |
| 5 | Historial de deshacer como línea de tiempo navegable | No (deshacer lineal) | Media | Alta | v0.5 |
| 6 | Barra inferior con ayudas según lo que estás haciendo | Parcial (`keymenu` fijo) | Alta | Baja | v0.1 base; v0.2 contextual |
| 7 | Pantalla de inicio con archivos recientes | No | Media | Baja | v0.2 |
| 8 | Modo sin distracciones | No | Media | Baja | v0.2 |

Detalle:

1. **Paleta difusa.** Escribes y encuentras cualquier comando, archivo abierto o
   ajuste. Usa `pkg/fuzzy` y `tui.filter_commands`. No mejora el `Ctrl-E` de
   micro, lo sustituye como forma principal de descubrir acciones.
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
| 9 | Abrir archivo rápido (búsqueda difusa de archivos) | Complementa la paleta; `pkg/fuzzy` + `pkg/walk` | Alta | Media | v0.2 |
| 10 | Buscar y reemplazar con resaltado en vivo | También desde la paleta | Alta | Media | v0.2 |
| 11 | Aviso de cambio en disco y recarga | Si el archivo cambió fuera; preguntar antes de pisar | Alta | Baja | v0.2 |
| 12 | Selección con teclado y ratón | Ratón y portapapeles del sistema | Alta | Media | v0.3 |
| 13 | Pestañas y archivos recientes en la barra | Abrir varios archivos | Alta | Media | v0.3 |
| 14 | Ajuste de línea suave y números de línea conmutables | Opciones simples en panel | Media | Baja | v0.3 |
| 15 | Detección de fin de línea (LF/CRLF) y codificación | Mostrar y conservar al guardar | Media | Baja | v0.2 |
| 16 | Recuperación tras cierre inesperado | Copia temporal periódica; ofrecer restaurar | Media | Media | v0.4 |
| 17 | Galería de temas con vista previa | Parte del panel de temas; útil para compartir temas | Media | Baja | v0.3 |
| 18 | Sangría automática y cierre de paréntesis | Como plugins de micro, pero discreto y conmutable | Media | Baja | v0.4 |
| 19 | Ayuda integrada navegable | Página de teclas y comandos sin salir del editor | Media | Baja | v0.2 |
| 20 | Temas claros y oscuros con detección del terminal | Cambia con el fondo del terminal | Media | Baja | v0.3 |

## Descartadas por ahora

- **Emular a Vim / modos:** va contra "sencillo como micro".
- **Sistema de plugins propio:** mucha complejidad y dependencias; primero el
  núcleo.
- **LSP y autocompletado inteligente:** útil, pero lejos de la v0.1 y muy
  costoso; revisar en el futuro.
