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
deshacer.

Criterio de aceptación: abrir un archivo, editarlo, deshacer, guardar y salir
sin pérdida de datos, en Linux, con la interfaz de `docs/UI.md`.

## Después de v0.1

Sin orden fijado; cada punto necesita idea aprobada. Detalle y evaluación en
`docs/IDEAS.md`.

- Paleta de comandos con búsqueda difusa.
- Barra inferior con ayudas según lo que estás haciendo (contextual).
- Panel visual de ajustes y temas con vista previa en vivo.
- Ver los cambios sin guardar respecto al disco.
- Búsqueda y reemplazo.
- Selección con ratón y portapapeles.
- Pestañas y múltiples archivos.
- Resaltado de sintaxis.
- Pantalla de inicio con archivos recientes.
- Modo sin distracciones.
- Temas que sigan los colores del escritorio Hyprland.
- Historial de deshacer como línea de tiempo navegable.
- Configuración y atajos personalizados.
- Empaquetado Linux.
- Windows: posible en el futuro (`.exe` + instalador Inno Setup); no se trabaja por ahora.
