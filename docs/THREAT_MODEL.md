# Threat model: Vein

<!-- threat-model-format: 1 -->

## System

Vein is a local terminal text editor written in Blood. It ships as an unpacked
Linux binary built from the `linux` branch (`main` core plus Linux layer). One
user runs it on their own files in a local terminal. The environment variables,
terminal input, the opened file, recovery journals, and the color and settings
configuration files are the external inputs. Tests, CI files, and documentation
do not ship.

## Principals

- P1 Local file system and same-directory writers: other local processes or
  users that can write next to the opened file or under the configuration and
  state directories (assumed trusted for the parent directories). Controls: the
  contents and metadata of the opened file, journals, and config files.
- P2 Terminal input and environment: the terminal emulator, pasted text, the
  terminal environment (`TERM`, `COLORTERM`, `HOME`, `XDG_*`, `VEIN_*`), and
  the file-path arguments. Controls: keys, paste bytes, environment values, and
  the path shown in the header. Trusted for: selecting the user's own files and
  rendering the editor; not trusted for text shown on screen or written into
  documents.
- P3 The operator: the user running Vein. Controls: opening files, editing,
  confirming dialogs, and authoring the TOML configuration files. Trusted for:
  their own configuration and data.

## Assets

- A1 User documents: the opened file and the text being edited must not be lost,
  corrupted, or silently changed.
- A2 Recovery journal: unsaved text kept in the private state directory must
  not be read, replaced, or cleared through a symlink or another file.
- A3 Terminal integrity: untrusted file names, file content, messages, and
  configuration errors must not inject terminal escape sequences or corrupt the
  display.
- A4 User environment: configuration loading must not read or write arbitrary
  files through symlinks, non-regular files, or unbounded reads.

## Wanted

- W1 Silent overwrite or loss of a user document through save, save review,
  external-change handling, journal recovery, or a race with another writer.
  Where: S1, S2, S5.
- W2 Escape sequences or control characters from file names, file content,
  paste, or configuration messages reaching the terminal. Where: S1, S4.
- W3 A configuration file or state file read, written, or cleared through a
  symlink, non-regular file, or path traversal outside the intended directory.
  Where: S3, S4.
- W4 Unbounded parsing or memory use from a large configuration file or a
  pathological lexer input that makes the editor unusable. Where: S3, S4, S6.
- W5 Incorrect color or theme data applied partially when the TOML is invalid,
  leaving the editor in an inconsistent state. Where: S3, S4.

## Not wanted

- N1 Defects in Blood 0.0.28 or its standard packages themselves.
  Reason: reported to the Blood project. Source: `SECURITY.md`.
- N2 Loss of a concurrently edited file in the unavoidable window between the
  disk recheck and the final rename.
  Reason: Blood 0.0.28 has no compare-and-swap replacement; documented
  limitation. Source: `SECURITY.md`, `docs/reports/2026-12-31-audit.md`.
- N3 Attacks that require the operator to deliberately configure a malicious
  `HOME`, `XDG_*`, `VEIN_*`, or terminal environment.
  Reason: trusted principals; not a new boundary. Source: `SECURITY.md`.
- N4 Performance of `pkg/syntax` or `pkg/toml` internals beyond the bounded
  inputs Vein passes.
  Reason: dependency code; Vein applies its own input limits. Source:
  `AGENTS.md`.

## Validation

- V1 A finding names the principal, the input, the file and symbol on the path,
  and the concrete consequence (lost text, exposed escape sequence, read or
  write outside the directory, or partial configuration).
- V2 Findings about save and journal behavior are checked against the unit
  tests and `tests/pty_e2e.py` on `linux`; findings about configuration use
  `config_tests.blood`; findings about rendering use `ui_tests.blood` and
  `app_tests.blood`.
- V3 The diff review runs no target code; it traces each path in the changed
  source.

## Surfaces

### S1 Editor input, rendering, and editing

- paths: `app.blood`, `ui.blood`, `core.blood`, `warnings.blood`, `diff.blood`
- reached by: P2
- input: terminal keys, paste bytes, resize events, file names, file content,
  and the active buffer.
- invariants:
  - I1 Untrusted text shown on screen is sanitized or drawn with
    `text_untrusted`. Enforced: `ui.blood` `draw`, `prompt_footer`, dialogs.
  - I2 Paste is routed by mode and drops NUL, DEL, C0/C1 controls, and excluded
    scalars. Enforced: `app.blood` `sanitize_paste`, `handle_event`.
  - I3 Typed C1 controls are ignored. Enforced: `app.blood` `editable_scalar`.
  - I4 Dialogs ignore paste, and only `Edit` inserts into the document.
    Enforced: `app.blood` `handle_event`.
  - I5 `draw` has no side effects and does not mutate `App`. Enforced:
    `ui.blood` `draw`.
- sinks: terminal output encoding, document mutation.

### S2 Save and external-change handling

- paths: `main.blood`, `save.blood`, `app.blood`
- reached by: P1, P2, P3
- input: the current document, the disk file, and the user's confirmation.
- invariants:
  - I1 Before writing, Vein rereads the disk and compares it with the
    confirmed state; a mismatch opens the external-change dialog. Enforced:
    `app.blood` `confirm_save_target`, `main.blood` `Effect.SaveNow`.
  - I2 Read errors block the save and keep the buffer modified. Enforced:
    `app.blood` `finish_save`, `main.blood` `Effect.Save`.
  - I3 Symlinks are followed for the opened file by design; writes keep
    existing file permissions. Enforced: `save.blood` `save_text`.
- sinks: `std.os.replace_file_bytes_with_mode` in `save_text`.

### S3 Configuration loading and persistence

- paths: `config.blood`, `config_tests.blood`, `main.blood`
- reached by: P1, P2, P3
- input: `colors.toml` and `settings.toml` text from the config directory, and
  environment variables that select the directory.
- invariants:
  - I1 Configuration directory and files are opened without following
    symlinks; only regular files are read. Enforced: `config.blood` (Linux
    layer).
  - I2 Reads are bounded to 256 KiB for `colors.toml` and 4 KiB for
    `settings.toml`. Enforced: `config.blood` (Linux layer).
  - I3 Missing files use defaults; invalid files report an error and keep the
    last valid configuration. Enforced: `app.blood` configuration effects,
    `config.blood` (Linux layer).
  - I4 `colors.toml` is never written by Vein; the active theme is persisted
    in `settings.toml` with an atomic write and mode 0600. Enforced:
    `config.blood` (Linux layer).
- sinks: config file read and `settings.toml` temporary create, rename, and
  directory sync.

### S4 TOML and theme validation

- paths: `theme.blood`, `theme_tests.blood`, `ui.blood`
- reached by: P2, P3, P1
- input: configuration text passed by the Linux layer as data.
- invariants:
  - I1 Unknown keys, wrong types, and non-`#RRGGBB` colors reject the whole
    file; no partial theme is applied. Enforced: `theme.blood` `parse_colors`.
  - I2 Defaults and custom themes build `tui.Theme` colors; every color depth
    (`Mono`, `C16`, `C256`, `Truecolor`) is derived from the palette. Enforced:
    `theme.blood`.
  - I3 The language name is always visible, including monochrome. Enforced:
    `ui.blood` header.
- sinks: theme selection, rendered colors.

### S5 Recovery journal

- paths: `journal.blood`, `save.blood`, `main.blood`
- reached by: P1, P2, P3
- input: unsaved editor text and the journal directory.
- invariants:
  - I1 Journal directory is opened with `O_NOFOLLOW`; the temp file is created
    with `O_EXCL | O_NOFOLLOW`; mode 0600; atomic rename through the directory
    descriptor. Enforced: `save.blood` `write_journal_in`.
  - I2 Reads require a regular file, valid UTF-8, and a matching stored path.
    Enforced: `save.blood` `read_journal_in`.
  - I3 Clear uses no-follow unlink and is best effort. Enforced: `save.blood`
    `clear_journal_in`.
- sinks: private state directory files.

### S6 Syntax lexing and highlighting cache

- paths: `highlight.blood`, `app.blood`, `ui.blood`
- reached by: P2, P1
- input: opened document text and the detected language.
- invariants:
  - I1 Language is detected only from the file extension,
    case-insensitively; unknown extensions stay plain. Enforced: `highlight.blood`.
  - I2 Lexing state is kept per line and invalidated from the first affected
    row; lexer work is bounded to the visible lines plus stale context.
    Enforced: `highlight.blood`.
  - I3 Highlighting uses `pkg/syntax` spans and never evaluates document
    content. Enforced: `highlight.blood`.
  - I4 Changing theme or redrawing reuses cached spans and does not lex again.
    Enforced: `highlight.blood`.
- sinks: `pkg/syntax` `lex_line`, rendering spans.

## Global invariants

- G1 `main` contains no operating-system paths, no FFI, and no platform
  branches. Enforced: `package.blood` dependency list, `AGENTS.md`.
- G2 External text shown in the terminal is sanitized before drawing. Enforced:
  `ui.blood` `draw` and `app.blood` messages.
- G3 Vein never executes content from edited or configuration files. Enforced:
  no process-spawn path in editor code.
- G4 Configuration files are read as data and never rewritten except
  `settings.toml` when the operator applies a theme. Enforced: Linux config
  loader.
