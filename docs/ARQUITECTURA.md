# Arquitectura de Vein

Qué va en cada rama y qué ofrecen los paquetes de Blood 0.0.28 que ya se
pueden reutilizar. Verificado en esta máquina con `blood 0.0.28`
(Linux x86-64) usando un paquete de prueba en `/tmp` (`blood pkg add` +
`blood map --sig`) y el repo de Blood en `/tmp/cloning/blood-repo`.

## Reparto de ramas

### `main` (núcleo común, sin código de sistema operativo)

- Bucle del editor y modelo del documento: búfer, líneas, cursor, selección,
  deshacer/rehacer.
- Comandos y paleta (lógica), búsqueda, ajustes y temas (datos y reglas).
- Resaltado de sintaxis: lexers, paletas por lenguaje y lectura del TOML de
  colores (sin rutas de SO).
- Panel de terminal: interfaz, foco, teclado, pintura de la pantalla VT y
  lógica de abrir/cerrar (sin spawn del SO).
- Pantallas y componentes de UI con `pkg/tui` (teclado, ratón, pintura,
  barra de estado, diálogos).
- Lectura/escritura de archivos con `std.sys.Fs` (sin rutas de SO ni FFI
  directa).
- Formato de configuración (TOML/JSON) y archivos recientes (datos).
- Tests de lógica y de pantalla con `tui.TestApp`.

### `linux` (capa Linux)

- Capa de terminal/entrada específica del SO si `pkg/terminal` no cubre algo.
- Tema que lee la paleta de Hyprland (archivos del escritorio) y la convierte
  en tema de Vein.
- Panel de terminal: arranque de la shell con `pkg/pty` (`pty.c`), señales,
  tamaño real de la ventana y lectura/escritura del PTY.
- Señales de proceso, terminal y redimensionado específicas.
- Binario sin empaquetar y su verificación de ejecución.

Regla: en `main` no hay `if` ni archivos de plataforma. Si algo de `linux`
sirve para el núcleo, se propone como idea y va por una rama desde `main`.

## Paquetes de Blood 0.0.28 revisados

### `pkg/tui` (verificado con `blood map`)

- UI de terminal retenida por celdas, sin C propio, sobre `pkg/terminal`,
  `ui.tokens`, `ui.doc` y `pkg/fuzzy`.
- Piezas útiles:
  - `tui.Runtime` + `tui.run` para el bucle, tamaño real y redimensionado.
  - `tui.View<Msg>`: `v.col`, `v.row`, `v.box`, `v.scroll`, `v.overlay`,
    `v.text`, `v.text_untrusted`, `v.button`, `v.input_box`, `v.rich`.
  - `tui.VList` para listas virtualizadas (líneas del archivo, paleta).
  - `tui.Theme` (colores semánticos: base, texto, acento, borde, estados) y
    `tui.to_term_style`.
  - `tui.filter_commands` y `tui.fuzzy_score` para la paleta.
  - `tui.chord`, `tui.matches_chord` para atajos.
  - `tui.kit`: `status_bar`, `key_hints`, `modal`, `confirm_dialog`, `toast`,
    `tabs`, `panel`, `card`, `spinner_glyph`, tabla.
  - `tui.TestApp` para probar pantallas sin terminal real.
  - `ui.tokens.wrap_break` / `str_width` para texto y anchos.
  - `tui.canvas` / `paint_canvas` para pintar sobre una rejilla de celdas.

### `pkg/terminal` (verificado con `blood map`)

- Celdas, rejilla, codificación por diferencias, entrada de teclado/ratón/pegado
  y host síncrono.
- `terminal.Screen`, `terminal.Grid`, `terminal.Host`, `terminal.WakeChannel`,
  `terminal.has_term_hazard`/`sanitize`.
- Incluye backend de consola Windows y limpieza de salida; Windows queda fuera
  por ahora, solo se usa el API común.

### `pkg/syntax` (verificado con `blood map` y el código)

- Lexer por líneas, sin C y sin asignaciones, en `namespace syntax`.
- `syntax.start(nombre)`, `syntax.lex_line`, `syntax.next`, `syntax.Span`,
  `syntax.Tone`, `syntax.Lang`.
- **Cobertura real frente a los lenguajes pedidos** (revisada en
  `lang_from_name` y el README):

| Lenguaje pedido | Estado en `pkg/syntax` 0.0.28 | Nota |
|---|---|---|
| C | Sí | `Lang.C`; incluye `.h`, `.m` |
| C++ | Parcial | `.cpp`, `.cc`, `.cxx`, `.hpp` van al lexer de **C**; no hay lexer propio de C++ |
| Java | No | No hay `Lang` ni extensión `.java` |
| Rust | Sí | `Lang.Rust` (`.rs`) |
| Python | Sí | `Lang.Python` (`.py`, `.py3`) |
| JavaScript | Sí | `Lang.WebScript`; comparte con TypeScript (`.js`, `.mjs`, `.jsx`, `.ts`, `.tsx`) |
| Blood | Sí | `Lang.Blood` (`.blood`) |
| Rattle (`.rt`) | No | No hay `Lang` ni extensión `.rt` |
| YAML | Sí | `Lang.Config` (`.yml`, `.yaml`) |
| TOML | Sí | `Lang.Config` (`.toml`); comparte lexer con YAML |
| JSON | Sí | `Lang.Json` (`.json`, `.jsonc`, `.json5`) |
| Markdown | No | No hay lexer de Markdown |
| shell | Sí | `Lang.Shell` (`.sh`, `.bash`, `.zsh`, `.fish`, `shell`) |

- **Conclusión de cobertura:** se reutilizan 9 de 13 (C, Rust, Python,
  JavaScript, Blood, YAML, TOML, JSON y shell). Hay que escribir o ampliar:
  **C++** (lexer propio), **Java**, **Rattle (`.rt`)** y **Markdown**.
- El resaltado con paleta por lenguaje, acento en la barra y colores TOML es
  cosa de Vein, no del paquete. Se usa `syntax` para los tonos y se mapean a
  colores configurables.
- No es necesario en v0.1; entra en v0.3.

### `pkg/pty` (verificado con `blood map` y `package.blood`)

- `namespace pty`: pseudo-terminal multiplataforma. En Linux/macOS usa `pty.c`
  (1 fuente C, `allow_ffi`); en Windows usa ConPTY en Blood puro (fuera de
  alcance por ahora).
- Piezas útiles: `pty.Pty.spawn(program, args, options)`,
  `read_some`/`write_all`, `resize(WinSize)`, `signal`, `try_wait`/`close`,
  `wait_handle` (`as_raw_fd`), `SpawnOptions` con `cwd` y `env` (heredar).
- **Dependencia del SO:** el arranque con `pty.c`, señales y manejo del fd
  van en la rama `linux`; `main` solo usa una interfaz común del panel.

### `pkg/vt` (verificado con `blood map` y el README)

- Emulador VT500/xterm en Blood puro (`caps: []`, sin FFI).
- Piezas útiles: `vt.Terminal.new(rows, cols)`, `feed(data)`, `rows`/`cols`,
  `resize`, `cursor`, `cell(row, col)`, `style_at`, `row_text`,
  `dirty_words`/`clear_dirty`, `title`, `cwd`, `is_alt_screen`, scrollback.
- Encaja con `pkg/pty`: se lee la salida del PTY, se pasa a `vt.Terminal` y se
  pinta en el panel con `pkg/tui`. Sin dependencia de Linux; va en `main`.
- Trae mucho más de lo que pide el panel (imágenes Kitty, sixel, protocolos);
  se usará lo básico.

### `pkg/diff` (verificado con `blood map` y README)

- Diff en Blood puro (`caps: []`): `diff.diff_lines`, `diff.compare`,
  `diff.format_unified`, `diff.apply_unified`, `diff.Differ`, `diff.edit_matches`.
- El paquete declara FFI/ABI C para exportar funciones, pero la comparación
  básica es Blood puro. Sirve para "cambios sin guardar respecto al disco" y
  para la línea de tiempo de deshacer.
- Se puede usar en `main` si se acepta el `allow_ffi`/callbacks que pide el
  paquete; revisar si se puede tomar solo la parte pura.

### `pkg/fuzzy` (verificado con `blood map` y README)

- Coincidencia difusa puntuada, sin capacidades ni FFI.
- `fuzzy.Matcher.new`, `score_only`, `match_indices`, `rank_lines`, `parse_terms`.
- Sirve para la paleta de comandos, abrir archivo rápido y filtros.

## Qué no se ha podido verificar

- **Ejecución real de `pkg/tui`/`pkg/terminal` en un terminal:** no se probó
  aquí; solo se verificaron firmas con `blood map` y se leyó el README.
  Comprobar en la rama `linux` al crear el primer binario.
- **Compilación con Clang 16+:** no se ejecutó `blood build` en este trabajo
  (no hay código del editor todavía). No se comprobó la versión de Clang.
- **`pkg/syntax` con los archivos reales y sus paletas:** no se probó
  `lex_line` con muestras de cada lenguaje; revisar al implementar v0.3.
  Los lexers de C++, Java, Rattle y Markdown no existen y no se probaron.
- **`pkg/pty`:** no se arrancó una shell real ni se probó `resize`/señales.
  `pty.c` necesita compilarse con Clang en Linux; no se compiló.
- **`pkg/vt`:** no se alimentó con salida real de una shell ni se comprobó el
  pintado de celdas en `pkg/tui`. Las pruebas de integración PTY+VT+panel están
  pendientes.
- **`pkg/diff` sin FFI:** no se probó si la parte pura se puede usar sin
  aprobar FFI/callbacks.
- **Comportamiento de `pkg/terminal` en terminales reales** (Kitty, tmux,
  TERM sin true color, 40 columnas): pendiente de probar.
- **Datos de Hyprland:** no se verificó el formato de la paleta activa ni cómo
  leerla desde Blood; se hará en la rama `linux` antes de cerrar la idea.
- **Windows:** fuera de alcance por ahora.
- **`micro` y plugins:** revisado con documentación pública en la web
  (README, opciones, canal de plugins, discusión de recientes), no instalando
  `micro`; puede haber plugins menores no listados.
