# Threat model: Vein

<!-- threat-model-format: 1 -->

## System

Vein is a local terminal text editor written in Blood. The build target is an
unpacked Linux binary from the `linux` branch (`main` core plus the Linux
layer). One user runs it on their own files in a local terminal. External
inputs are terminal keys and paste, the terminal environment, file paths, the
opened file, recovery journals under the state directory, and the TOML
configuration files under the config directory.

Status labels used in this document:

- `implemented`: code and tests exist in this revision.
- `planned`: accepted or future work; no claim is made in this revision.
- `assumption`: trusted behavior outside Vein's boundary.
- `limitation`: known residual risk, documented and accepted.

## Principals

- P1 Local file system and same-directory writers: other local processes or
  users that can write next to the opened file or under the configuration and
  state directories. The parent directories are an `assumption` (trusted).
  Controls: contents and metadata of the opened file, journals and config
  files.
- P2 Terminal input and environment: the terminal emulator, pasted text, the
  terminal environment (`TERM`, `COLORTERM`, `HOME`, `XDG_*`, `VEIN_*`), and
  file-path arguments. Controls: keys, paste bytes, environment values and the
  path shown in the header. Not trusted for text shown on screen or written
  into documents.
- P3 The operator: the user running Vein. Controls: opening files, editing,
  confirming dialogs and authoring configuration files. Trusted for their own
  configuration and data (`assumption`).

## Assets

- A1 User documents: the opened file and the text being edited must not be
  lost, corrupted, or silently changed.
- A2 Recovery journal: unsaved text kept in the private state directory must
  not be read, replaced, or cleared through a symlink or another file.
- A3 Terminal integrity: untrusted file names, file content, messages and
  configuration errors must not inject terminal escape sequences or corrupt
  the display.
- A4 User environment: configuration loading must not read or write arbitrary
  files through symlinks, non-regular files, or unbounded reads.

## Wanted

- W1 Silent overwrite or loss of a user document through save, save review,
  external-change handling, journal recovery, or a race with another writer.
  Where: S2, S5.
- W2 Escape sequences or control characters from file names, file content,
  paste, configuration messages, or integrated-terminal shell output reaching the
  real terminal. Where: S1, S4, S7.
- W3 A configuration or state file read, written, or cleared through a
  symlink, non-regular file, or path traversal outside the intended directory.
  Where: S3, S5.
- W4 Unbounded parsing or memory use from a large configuration file, a
  pathological lexer input, or untrusted terminal output that makes the editor
  unusable. Where: S3, S4, S6, S7.
- W5 Incorrect color or theme data applied partially when the TOML is invalid,
  leaving the editor in an inconsistent state. Where: S3, S4.
- W6 A terminal child process left running or unreaped (zombie) after the
  panel closes or Vein exits. Where: S7.

## Not wanted

- N1 Defects in Blood 0.0.28 or its standard packages themselves.
  Reason: reported to the Blood project. Source: `SECURITY.md`.
- N2 Loss of a concurrently edited file in the unavoidable window between the
  disk recheck and the final rename.
  Reason: Blood 0.0.28 has no compare-and-swap replacement. Status:
  `limitation`. Source: `SECURITY.md`, `save.blood` `save_text`.
- N3 Attacks that require the operator to deliberately configure a malicious
  `HOME`, `XDG_*`, `VEIN_*`, or terminal environment.
  Reason: trusted principal; not a new boundary. Status: `assumption`.
- N4 Performance of `pkg/syntax` or `pkg/toml` internals beyond the bounded
  inputs Vein passes.
  Reason: dependency code; Vein applies its own input limits. Status:
  `assumption`.
- N5 v0.5 items outside the analyzed scope (Hyprland theme import, Windows
  layer, shell integration beyond the Linux PTY panel). Status: `planned`; no
  code or claims exist in this revision.

## Validation

- V1 A finding names the principal, the input, the file and symbol on the
  path, and the concrete consequence (lost text, exposed escape sequence, read
  or write outside the directory, or partial configuration).
- V2 Findings about save and journal behavior are checked against
  `save_tests.blood` and `tests/pty_e2e.py` (sections 22–23, 29–31);
  configuration findings against `config_tests.blood` and PTY section 32;
  rendering against `ui_tests.blood` and `ui_v03_tests.blood`; TOML/highlight
  against `theme_tests.blood` and `highlight_tests.blood`.
- V3 The diff review runs no target code; it traces each path in the changed
  source.

## Surfaces

### S1 Editor input, rendering, and editing

- paths: `app.blood`, `ui.blood`, `core.blood`, `language.blood`,
  `warnings.blood`, `diff.blood`
- reached by: P2
- input: terminal keys, paste bytes, resize events, file names, file content,
  and the active buffer.
- invariants:
  - I1 `[implemented]` Untrusted text shown on screen is sanitized or drawn
    with `text_untrusted`; syntax segments pass through `terminal.sanitize`
    in `ui.blood` `rich_segment`, and filenames/messages use
    `text_untrusted`. Tests: `ui_tests.blood`, `ui_v03_tests.blood`,
    `tests/pty_e2e.py` (warnings, dangerous chars).
  - I2 `[implemented]` Paste is routed by mode and drops NUL, DEL, C0/C1
    controls, and excluded scalars in `app.blood` `sanitize_paste`,
    `handle_event`. Dialogs ignore document insertion.
  - I3 `[implemented]` Typed C1 controls are ignored in `app.blood`
    `editable_scalar`. Tests: `app_tests.blood`.
  - I4 `[implemented]` Dialogs ignore paste, and only `Edit` inserts into the
    document. Tests: `app_tests.blood`.
  - I5 `[implemented]` `draw` has no side effects, does not mutate `App` and
    never lexes; highlighting is updated by `App.ensure_highlight` before
    drawing. Tests: `highlight_tests.blood` ("app highlight stays cached
    across draw and theme changes"), `ui_tests.blood`.
- sinks: terminal output encoding, document mutation.

### S2 Save and external-change handling

- paths: `main.blood`, `save.blood`, `app.blood`
- reached by: P1, P2, P3
- input: the current document, the disk file, and the user's confirmation.
- invariants:
  - I1 `[implemented]` Before writing, Vein rereads the disk and compares it
    with the confirmed state; a mismatch opens the external-change dialog.
    Enforced: `app.blood` `confirm_save_target`, `main.blood` `Effect.SaveNow`.
    Tests: `app_tests.blood`, `tests/pty_e2e.py` section 29.
  - I2 `[implemented]` Read errors and write errors block the save and keep
    the buffer modified; Save As keeps its target pending until a successful
    save, and cancelling Save As keeps the original path. Enforced:
    `app.blood` `finish_save`, `save_target`, `has_pending_path`,
    `show_save_as_review`, `main.blood` `Effect.Save`/`Effect.SaveNow`.
    Tests: `app_tests.blood`, `save_tests.blood`, PTY section 31.
  - I3 `[implemented]` Existing read-only files (mode without write bits, or
    an effective access check failure) are refused before writing; the buffer
    stays modified and Save As to another path is still allowed. Enforced:
    `save.blood` `check_writable_target`, `save_text`. Tests:
    `save_tests.blood`, PTY section 31.
  - I4 `[implemented]` A final symlink is followed by design for the opened
    file; writes keep existing permissions. Enforced: `save.blood`
    `resolve_target`, `save_text`. Tests: `save_tests.blood`, PTY section 12.
  - I5 `[limitation]` A writer between the disk recheck and the final rename
    can still be overwritten (N2). No compare-and-swap exists in Blood
    0.0.28; documented in `SECURITY.md`.
- sinks: `std.os.replace_file_bytes_with_mode` in `save_text`.

### S3 Configuration loading and persistence

- paths: `config.blood`, `config_tests.blood`, `main.blood`, `theme.blood`
- reached by: P1, P2, P3
- input: `colors.toml` and `settings.toml` text from the config directory, and
  environment variables that select the directory (`VEIN_CONFIG_DIR`,
  `XDG_CONFIG_HOME`, `HOME`).
- invariants:
  - I1 `[implemented]` The config directory itself is checked with `lstat`
    and rejected if it is a symlink; config files are checked with `lstat`,
    opened with `O_NOFOLLOW | O_NONBLOCK`, and required to be regular files.
    Symlinks and non-regular files (directories, FIFOs) are rejected.
    Enforced: `config.blood` `load_config_in`, `read_config_file`.
    Tests: `config_tests.blood`, PTY section 32.
  - I2 `[implemented]` Reads are bounded to 256 KiB for `colors.toml` and
    4 KiB for `settings.toml`; files over the limit are rejected before use.
    Enforced: `config.blood` `COLORS_LIMIT`, `SETTINGS_LIMIT`. Tests:
    `config_tests.blood`.
  - I3 `[implemented]` Missing files use defaults; invalid files report an
    error in the footer and keep the default/previous configuration.
    Enforced: `main.blood` `apply_config`, `Effect.ReloadColors`,
    `config.blood` `load_config_in`. Tests: `config_tests.blood`, PTY
    section 32.
  - I4 `[implemented]` `colors.toml` is never written by Vein. The active
    theme is persisted in `settings.toml` with an atomic temp-file create
    (`O_CREAT | O_EXCL | O_NOFOLLOW`), `fchmod 0600`, `fsync`, rename through
    the directory descriptor, and directory sync; the config directory is
    chmod 0700 and symlinked paths are rejected. Enforced: `config.blood`
    `save_theme_in`. Tests: `config_tests.blood`, PTY section 32.
  - I5 `[assumption]` The operator's parent directories and `HOME`/`XDG_*`/
    `VEIN_*` selection are trusted (P3/N3). A race on intermediate parent
    components is outside this boundary; the final directory and file use
    no-follow checks and descriptors.
- sinks: config file read and `settings.toml` temporary create, rename, and
  directory sync.

### S4 TOML and theme validation

- paths: `theme.blood`, `theme_tests.blood`, `ui.blood`, `app.blood`
- reached by: P2, P3, P1
- input: configuration text passed by the Linux layer as data.
- invariants:
  - I1 `[implemented]` Unknown top-level, interface, language and tone keys,
    wrong types, non-`#RRGGBB` colors and malformed TOML reject the whole
    file; no partial theme is applied. Enforced: `theme.blood` `parse_colors`,
    `parse_settings`. Tests: `theme_tests.blood` (including seeded fuzz).
  - I2 `[implemented]` Defaults and custom themes build `tui.Theme` colors;
    every color depth (`Mono`, `C16`, `C256`, `Truecolor`) is derived from the
    palette, and monochrome falls back to default terminal colors with text
    attributes. Enforced: `theme.blood` `resolve_theme`, `resolve_color`,
    `tone_style`. Tests: `theme_tests.blood`, `ui_v03_tests.blood`.
  - I3 `[implemented]` The language name is always visible, including
    monochrome and basic mode. Enforced: `ui.blood` `draw_editor`,
    `draw_basic`. Tests: `ui_v03_tests.blood`.
  - I4 `[implemented]` Theme preview only changes what is drawn; the active
    theme and `settings.toml` change only on `Enter`, and `Esc` restores the
    previous active theme. Enforced: `app.blood` `handle_themes`, `ui.blood`
    `active_theme_def`. Tests: `ui_v03_tests.blood`, PTY section 32.
  - I5 `[assumption]` `pkg/toml` parses within Vein's input size caps; parser
    internals are dependency code (N4).
- sinks: theme selection, rendered colors.

### S5 Recovery journal

- paths: `journal.blood`, `save.blood`, `main.blood`
- reached by: P1, P2, P3
- input: unsaved editor text and the journal directory.
- invariants:
  - I1 `[implemented]` Journal files are per canonical path key and per
    session. The directory is opened with `open_dir_nofollow`, temporary files
    use `O_CREAT | O_EXCL | O_NOFOLLOW`, files are mode 0600 inside a 0700
    directory, and rename/unlink use directory descriptors. Enforced:
    `save.blood` `write_session_journal_in`, `clear_session_journal_in`,
    `canonical_journal_key`. Tests: `save_tests.blood`, PTY section 31.
  - I2 `[implemented]` Reads open through the no-follow directory descriptor,
    require a regular file under 16 MiB, valid UTF-8, and a matching stored
    path key. Enforced: `save.blood` `read_named_journal`. Tests:
    `save_tests.blood`.
  - I3 `[implemented]` Clearing uses no-follow unlink and each session clears
    only its own journal; two live sessions do not delete each other's file.
    Enforced: `save.blood` `clear_journal_file_in`, `main.blood` session
    journal handling. Tests: `save_tests.blood`, PTY section 31.
  - I4 `[implemented]` Relative and symlinked forms of the same path share one
    canonical key; identical relative names in different directories do not
    collide. Enforced: `save.blood` `canonical_journal_key`,
    `journal_key_for` in `main.blood`. Tests: `save_tests.blood`, PTY
    section 31.
  - I5 `[implemented]` Legacy single-entry journals whose stored path is not
    canonical absolute are not restored; they are reported and kept on disk.
    Multiple valid recoveries report and keep the unoffered entries. Enforced:
    `save.blood` `read_legacy_at`, `scan_recoveries_in`, `main.blood` startup
    messages. Tests: `save_tests.blood`, PTY section 31.
  - I6 `[limitation]` Hard links are not detected: two hard-linked paths have
    different canonical path keys and separate journals. Documented in
    `docs/ARQUITECTURA.md`, `SECURITY.md` and the v0.3 report.
  - I7 `[limitation]` Unnamed buffers do not write journals because recovery
    is keyed by path; there is no anonymous recovery UI.
- sinks: private state directory files.

### S6 Syntax lexing and highlighting cache

- paths: `highlight.blood`, `language.blood`, `app.blood`, `ui.blood`
- reached by: P2, P1
- input: opened document text and the detected language.
- invariants:
  - I1 `[implemented]` Language is detected only from the file extension,
    case-insensitively; unknown extensions stay plain. C++ uses the C lexer as
    a basic compatibility mode; Java, Rattle and Markdown are detected but
    remain plain text. Enforced: `language.blood` `detect_language`,
    `Language.lexer_name`. Tests: `highlight_tests.blood`.
  - I2 `[implemented]` Lexing is lazy: only rows up to the visible viewport
    are lexed by `App.ensure_highlight`, with per-line `syntax.Lexer`
    checkpoints; edits invalidate from the changed row only. Enforced:
    `highlight.blood` `HighlightCache.invalidate_from`, `ensure`, and
    `Editor.changed_from`. Tests: `highlight_tests.blood` (lazy, incremental,
    20,000 lines).
  - I3 `[implemented]` Highlighting uses `pkg/syntax` line spans and never
    evaluates document content. Enforced: `highlight.blood` `ensure`. Seeded
    fuzz over random lexer lines: `highlight_tests.blood`.
  - I4 `[implemented]` `draw` never lexes; changing theme or color depth
    reuses cached spans and does not re-lex. Enforced: `ui.blood` `draw`,
    `app.blood` `active_tui_theme`. Tests: `highlight_tests.blood`.
  - I5 `[assumption]` `pkg/syntax` per-line scanning and its failed-regex
    budget are dependency code; Vein passes one line at a time (N4).
- sinks: `pkg/syntax` `lex_line`, rendering spans.

## Global invariants

- G1 `[implemented]` `main` contains no operating-system source files, no FFI
  declarations or calls in core files, and no platform branches; its
  `package.blood` does not depend on `pkg/pty` or `pkg/vt`. Enforced:
  `package.blood` dependency list, `AGENTS.md`, CI `main` (no
  `main.blood`/`save.blood`/`config.blood`/`terminal_panel.blood`).
- G2 `[implemented]` External text shown in the terminal is sanitized before
  drawing, including syntax spans. Enforced: `ui.blood` `rich_segment`,
  `text_untrusted`, `app.blood` messages.
- G3 `[implemented]` Vein never executes content from edited or configuration
  files. The only process-spawn path is the explicit integrated-terminal action
  on Linux (`Ctrl+T` or palette `Terminal`), which runs `$SHELL` (fallback
  `/bin/sh`) through `pkg/pty` in the Linux layer. Core `main` has no OS paths,
  no FFI and no spawn path; `pkg/pty` is not used until v0.5 on `linux`.
- G4 `[implemented]` Configuration files are read as data and never rewritten
  except `settings.toml` when the operator applies a theme. Enforced:
  `main.blood` `Effect.SaveTheme`, `config.blood` `save_theme_in`.
- G5 `[implemented]` Integrated-terminal output is untrusted input. Raw PTY
  bytes are fed only into the pure `pkg/vt` emulator; only plain-text rows and
  the plain-text title are drawn through `text_untrusted` and
  `terminal.sanitize`. Shell escape sequences (OSC 52, titles, malformed CSI)
  are consumed by `pkg/vt` and never forwarded to the real terminal. Enforced:
  `main.blood` terminal pump, `terminal_panel.blood`, `ui.blood`
  `draw_terminal_panel`; tests `terminal_tests.blood` and
  `tests/pty_e2e.py` (OSC 52, title, malformed sequences).

## Dependency pins and build inputs

- `[implemented]` `pkg/syntax` and `pkg/toml` are pinned in `package.lock` to
  the official Blood source at commit
  `c3b7430d145ebedb7248e0b92a86780d14c8c211` with blake3 hashes
  `cd4e2118b19a6542432dbf492013bc92334e8b6ac1a4ec74a1a1d7d20f935891` and
  `8b3f303c8b4fbc3ea24d7c42f94b2920a6966a402181104258ab8a4759dbf10f`.
  Neither adds FFI or capabilities.
- `[implemented]` Local skills are verified with SHA-256 against
  `scripts/skills.sha256` by `scripts/install-skills.sh`; existing skill
  directories are never overwritten or deleted by the script.
- `[implemented]` The release workflow runs only on pushed `v*` tags, pins
  `actions/checkout` to a commit SHA, verifies the downloaded Blood archive
  against the upstream `SHA256SUMS.txt`, and uses `GITHUB_TOKEN` with
  `contents: write` only in that tag-triggered job.

## v0.4 updates

- Clipboard read is restricted to explicit paste, a 150 ms deadline, bounded
  size and sanitization before insertion; unsupported or failed reads fall back
  to the internal clipboard with a message.
- Deferred journaling adds a bounded loss window on `SIGKILL`/power loss before
  the 250 ms debounce or 1 s maximum flush; normal exits, saves and catchable
  signals flush pending text.
- Terminal mouse sequences are ignored outside Edit mode and when disabled;
  wide glyph and tab mapping uses the display byte mapper.
- No integrated terminal or shell execution exists in v0.4.

## v0.5 updates

- S7 `[implemented]` Integrated Linux terminal panel. Launched only by the
  operator with `Ctrl+T` or palette `Terminal`; runs `$SHELL` (fallback
  `/bin/sh`) with `pkg/pty` in the Linux layer and parses bytes with pure
  `pkg/vt` (both pinned to Blood v0.0.28 commit `c3b7430d145e`).
  - While the panel has focus, all keys except `Ctrl+T` are forwarded to the
    shell; `Ctrl+C` reaches the shell as `0x03`. Mouse wheel scrolls local
    scrollback and window resize updates the PTY size (`TIOCSWINSZ`).
  - Shell output, including OSC 52, title changes and malformed escape
    sequences, is never copied to the host terminal or clipboard. Only
    `terminal.sanitize`-cleaned plain lines and title are rendered.
  - Closing a running terminal or quitting with a running process asks for
    confirmation; `Pty.close`/`Pty.kill_and_close` reap the child and its
    session (no zombies; tested in `tests/pty_e2e.py`).
  - If a command in the terminal changes the open file on disk, the editor
    shows a warning message while the panel is open (tested in
    `tests/pty_e2e.py`).
  - `limitation`: the shell runs with the operator's full privileges and can
    modify any file the operator can, including the open file; the warning
    does not prevent the change. `$SHELL` is read from the environment
    (`assumption`, trusted operator environment). The pump reads at most 16
    chunks per loop turn and formats at most 2000 plain lines for the panel;
    heavy shell output can still consume CPU, and `pkg/vt` is dependency code.

### S8 CLI arguments

- paths: `main.blood`, `app.blood`, `usability_tests.blood`,
  `tests/pty_e2e.py`
- reached by: P2
- input: process arguments (`argv`).
- invariants:
  - I1 `[implemented]` `--version`/`-V` and `--help`/`-h` are handled before
    opening the terminal, files, configuration or state. They write fixed
    messages to standard output and return exit code 0; write failures do not
    change the exit code. Tests: `tests/pty_e2e.py` CLI section.
  - I2 `[implemented]` Any other first argument is a file path handled by the
    normal load flow and its existing controls (S2, S5). No argument is
    executed or passed to a shell.
- sinks: standard output, file loading through the normal path.

## v0.7 updates

- Accent input is validated as strict `#RRGGBB` and checked for 4.5:1 WCAG
  contrast against the active theme background and selection before it is
  stored; invalid or unreadable values never reach rendering silently. A
  stored custom accent that does not meet the target on another theme falls
  back to that theme accent while the preference remains stored. Presets use
  per-mode values. Enforced: `theme.blood` `parse_hex_color`,
  `contrast_ratio`, `accent_readable`, `accent_presets`; `app.blood`
  `active_theme_def`, `apply_accent_edit`, `accent_falling_back`. Tests:
  `theme_tests.blood`, `v07_tests.blood`, `tests/pty_e2e.py`.
- `settings.toml` saves merge only known keys into the existing document and
  preserve comments, unknown keys and unknown command slugs; the merged text
  is validated before the existing atomic writer (`O_CREAT | O_EXCL |
  O_NOFOLLOW`, `fchmod 0600`, fsync, rename via directory descriptor, directory
  sync) runs. Symlinked config paths remain rejected and invalid TOML is not
  overwritten. An unset accent is not written. Enforced: `config.blood`
  `merge_settings_text`, `save_settings_in`; `theme.blood` `parse_settings`.
  Tests: `config_tests.blood`.
- Keyboard capture accepts `Enter` and `Tab` through the existing keymap
  validation and conflict checks; no new command or execution path was added.
  Transient message deadlines (1.5 s normal, 5 s errors) use the same
  monotonic event-loop timer. No FFI, syscall, network or new configuration
  path was added by v0.7 or by the `main`/`linux` sync.
- Residual risks are unchanged: trusted environment and parent directories,
  the recheck-to-rename window without compare-and-swap, hard-link journals and
  operator-privileged shell access from v0.5. The v0.7 review found no
  unresolved high findings.

## v0.6 updates

- Settings and keybindings are parsed with the existing strict TOML limits and
  writer. `[keys]` entries are validated as supported chords and checked for
  duplicates before acceptance; invalid or conflicting files are not written
  over valid ones. `settings.toml` is replaced through a temporary file, sync
  and rename with mode 0600, and symlinked/non-regular targets are rejected.
  `[keys]` only changes command dispatch; it cannot introduce new commands or
  execute file content.
- Conflict resolution is explicit and bounded: unbind the previous owner or
  swap the two shortcuts, with `Esc` cancelling. An unbound command remains in
  the command table and Help, so no action becomes unreachable. Restore defaults
  is explicit and rewrites the same validated settings file.
- Transient footer expiry uses the monotonic clock and the existing event loop;
  it only clears transient text. Persistent integrity warnings keep
  `message_until == 0` and are not expired. A new transient message replaces
  the old one and restarts its deadline.
- Adaptive diff dialogs change layout/width and clipping only. Diff content,
  limits, sanitization and the no-Git/no-FFI constraint are unchanged. The
  two-row footer is a layout decision shared by drawing and input handling.
- Mouse wheel scrolling in diffs and modal lists reuses parsed terminal mouse
  events and existing geometry; it does not add an ANSI parser, FFI or syscall.
  Mouse disabled suppresses mouse effects, and coordinates remain bounded by
  list/document geometry.
- Tests and evidence: `v06_tests.blood`, `config_tests.blood`,
  `usability_tests.blood`, `tests/pty_e2e.py` and regenerated PTY captures in
  `docs/reports/screens/`. The security review found no unresolved high
  findings; residual risks remain the trusted environment/config/state paths,
  the recheck-to-rename window without compare-and-swap, and operator-privileged
  terminal access documented under v0.5.
