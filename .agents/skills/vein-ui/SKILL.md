---
name: vein-ui
description: Reglas para construir la interfaz de Vein en terminal. Usar antes de cambiar pantallas, estilos, atajos o temas.
---

# Interfaz de Vein

Identidad: editor tan sencillo como `micro`, con interfaz bonita que se
descubre sola, sin memorizar atajos.

Leer primero: `docs/UI.md` (bocetos y reglas) y `blood guide ui`.

## Construir con

- `pkg/tui` sobre `pkg/terminal` (`tui.Runtime`, `tui.View<Msg>`,
  `tui.kit.status_bar`/`key_hints`/`modal`/`toast`, `tui.VList`,
  `tui.filter_commands`).
- Colores y temas con `tui.Theme` / `ui.tokens.Theme`; nunca valores sueltos.
- Texto externo con `v.text_untrusted` o `terminal.sanitize`.
- Verificar firmas con `blood map`/`blood show`; no inventar APIs.

## Reglas

1. **Paleta primero:** la paleta (`Ctrl+P`) es la forma principal de usar Vein.
   Todo comando, ajuste, tema, archivo y el panel de terminal se abren desde
   ella; el atajo se muestra al lado.
2. **Contextual:** la barra inferior muestra solo las teclas útiles para el
   estado actual (editar, confirmar, paleta, diálogo, panel de terminal).
3. **Discreta:** el texto manda; adornos, bordes y colores de acento con
   moderación. El rojo solo para errores reales.
4. **Clara:** un acento para foco/selección/modificado. Contraste cómodo
   (objetivo 4.5:1). Degradar color según `ColorDepth`.
5. **`Esc` cierra la capa de arriba**, nunca descarta cambios sin preguntar.
   Dentro del panel de terminal, `Esc` va a la shell.
6. **Atajos base:** `Ctrl+S` guardar, `Ctrl+Q` salir, `Ctrl+Z`/`Ctrl+Y`
   deshacer/rehacer, `Ctrl+F` buscar, `Ctrl+P` paleta, `Ctrl+T` panel de
   terminal. Nada raro sin pasar antes por la paleta.
7. **Sintaxis (v0.3):** el nombre del lenguaje siempre visible; una paleta
   distinguible por lenguaje; acento del lenguaje en la barra; colores en TOML
   sin recompilar; legible en truecolor y 256 colores. No depender solo del
   color.
8. **Terminal (v0.4):** se abre con `Ctrl+T` o la paleta; enfocado, las teclas
   van a la shell salvo `Ctrl+T`; usa `$SHELL`; el panel va debajo si hay menos
   de 80 columnas.
9. **Terminales pequeñas:** mínimo 40×10. Bajo 60 columnas, ocultar números de
   línea y acortar estado; nada de romper líneas de ayuda.
10. **Tamaño variable:** redimensionar recompone sin reiniciar; conservar
    cursor y desplazamiento; el panel recibe el nuevo tamaño.
11. **Dibujo repetible:** `draw` se puede llamar varias veces por frame; no
    guardar estado dentro de `draw`.
12. **Todo con prueba:** pantallas con `tui.TestApp` y `blood test`; luego
    `blood check` y `blood lint`.
