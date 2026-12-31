# ROADMAP de Vein

## v0.1 — primera versión mínima con base visual

Alcance: abrir, editar, guardar, deshacer y salir, con una interfaz cuidada.

- Abrir un archivo desde la línea de comandos (`vein archivo.txt`).
- Editar texto en terminal: escribir, borrar, mover cursor, nuevas líneas.
- Guardar (`Ctrl+S`) y guardar al salir si hay cambios sin guardar.
- Deshacer y rehacer.
- Salir (`Ctrl+Q`) con aviso si hay cambios pendientes.
- Navegar el archivo (flechas, inicio/fin, página arriba/abajo).
- Una barra de estado simple: nombre del archivo, línea y columna, modificado.
- Base visual: tema oscuro limpio, barra inferior con las teclas útiles según
  el modo (editar, guardar, confirmar), y bordes/espaciado consistentes
  (`docs/UI.md`).

Fuera de v0.1: pestañas, resaltado de sintaxis, búsqueda, portapapeles del
sistema, configuración, paleta de comandos, temas con vista previa, inicio con
recientes, modo sin distracciones, diff sin guardar, línea de tiempo de
deshacer, panel de terminal.

Criterio de aceptación: abrir un archivo, editarlo, deshacer, guardar y salir
sin pérdida de datos, en Linux, con la interfaz de `docs/UI.md`.

## v0.2 — paleta de comandos (función principal)

- Paleta de comandos con búsqueda difusa, la forma principal de descubrir y
  ejecutar todo en Vein (`Ctrl+P`).
- Barra inferior con ayudas según lo que estás haciendo (contextual).
- Pantalla de inicio con archivos recientes.
- Modo sin distracciones.
- Abrir archivo rápido, buscar y reemplazar, aviso de cambio en disco y ayuda
  integrada (ideas relacionadas, `docs/IDEAS.md`).

## v0.3 — resaltado de sintaxis y temas

- Resaltado para C, C++, Java, Rust, Python, JavaScript, Blood, Rattle (`.rt`),
  YAML, TOML, JSON, Markdown y shell.
- Paleta por defecto muy distinguible por lenguaje y color de acento del
  lenguaje en la barra de estado.
- Colores configurables en TOML, sin recompilar.
- Legible con truecolor y con 256 colores; nombre del lenguaje siempre visible.
- Panel visual de ajustes y temas con vista previa en vivo.
- Ver los cambios sin guardar respecto al disco.
- Completar los lexers que faltan en `pkg/syntax`: C++, Java, Rattle y Markdown.

## v0.4 — panel de terminal y temas del escritorio

- Panel de terminal integrado (`Ctrl+T` o paleta), con la shell de `$SHELL`;
  las teclas van a la shell con el panel enfocado salvo la de salir.
- Parte Linux del panel en la rama `linux`.
- Temas que sigan los colores del escritorio Hyprland (rama `linux`).
- Recuperación tras cierre inesperado, sangría automática y cierre de
  paréntesis.

## v0.5 y después

- Historial de deshacer como línea de tiempo navegable.
- Selección con ratón y portapapeles, pestañas, configuración y atajos
  personalizados.
- Empaquetado Linux.
- Windows: posible en el futuro (`.exe` + instalador Inno Setup); no se trabaja
  por ahora.

Cada punto necesita idea aprobada. Detalle y evaluación en `docs/IDEAS.md`.
