# Installation

This page describes how to build and run Vein `0.7.0-alpha` on Linux
x86_64. It is a tutorial, not a packaging claim: Vein has not been tested on
other CPU architectures, and this document does not claim compatibility with a
specific distribution or glibc version beyond what the build and the produced
binary require.

Vein is a terminal text editor written in Blood. It needs a real terminal on
standard input. The integrated terminal panel additionally needs `/dev/ptmx`
and a POSIX shell (`$SHELL`, otherwise `/bin/sh`).

## 1. Requirements

For building and running on Linux x86_64:

- A Linux x86_64 system (64-bit x86 CPU). The build uses the baseline x86-64
  ISA with SSE2.
- A C toolchain usable by Blood, normally Clang 16 or newer. Blood compiles
  native code for the Linux layer.
- Blood `0.0.28` (commit `#de7e0ab5`), pinned by this project. Do not use an
  unknown or newer Blood version for a build that must match these instructions.
- `git` to fetch the `linux` branch.
- Python 3 for the end-to-end and capture tests (`tests/pty_e2e.py`,
  `tests/capture_screens.py`).
- A terminal of at least 40x10 cells; 80x24 or larger is recommended. The
  integrated terminal needs `/dev/ptmx`.

The produced binary links dynamically against glibc. Build and run it on a
system with a compatible glibc; if the loader reports a missing
`GLIBC_2.x` symbol, use a newer build host or a newer system, not a different
Vein feature. No particular distribution is required or tested here.

## 2. Install Blood 0.0.28

Use the official release asset for Linux x86_64, pinned to `0.0.28`, and check
its checksum before installing. The release also publishes `SHA256SUMS.txt`.

```sh
set -euo pipefail
ver=0.0.28
archive="blood-${ver}-linux-x86_64.tar.gz"
base="https://github.com/anomalyco/blood/releases/download/v${ver}"
tmp="$(mktemp -d)"
curl -fSL "${base}/${archive}" -o "${tmp}/${archive}"
curl -fSL "${base}/SHA256SUMS.txt" -o "${tmp}/SHA256SUMS.txt"
(
  cd "${tmp}"
  grep "  ${archive}\$" SHA256SUMS.txt > archive.sha256
  sha256sum -c archive.sha256
)
tar -xzf "${tmp}/${archive}" -C "${tmp}"
mkdir -p "${HOME}/.local/bin"
install -m 0755 "${tmp}/blood" "${HOME}/.local/bin/blood"
rm -rf "${tmp}"
"${HOME}/.local/bin/blood" --version
```

The last command must print `blood 0.0.28` (the exact commit suffix is
`#de7e0ab5`). If `blood` is already on your `PATH`, verify that it is this
version before building:

```sh
blood --version
```

If the archive layout differs on a future mirror, extract it and run the
`blood` binary from the extracted directory; do not replace 0.0.28 with an
unverified build.

## 3. Clone the `linux` branch and build

The editable program lives on the `linux` branch, which contains the Linux
layer on top of the common `main` core.

```sh
git clone -b linux https://github.com/elCDP1/vein.git ~/src/vein
cd ~/src/vein
blood build
```

`blood build` writes the `vein` executable in the repository root. The binary
is a build artifact and is not tracked by Git.

## 4. Check the build and CLI

Run these from the repository root:

```sh
blood --version          # blood 0.0.28 (#de7e0ab5)
./vein --version         # vein 0.7.0-alpha
./vein --help

blood check
blood test
blood lint
blood build
python3 tests/pty_e2e.py ./vein
```

`blood test --fuzz 300` is the heavier seed run used on the `linux` branch; it
takes longer and can be skipped for a quick check. The PTY test starts the real
binary in a pseudoterminal and exercises saving, recovery, diffs, settings,
keybindings, mouse, the integrated terminal and the CLI.

## 5. Put `vein` on your PATH

A symbolic link in `~/.local/bin` is the simplest option. Replace the path with
your checkout if it is different.

```sh
mkdir -p "${HOME}/.local/bin"
ln -sf "${HOME}/src/vein/vein" "${HOME}/.local/bin/vein"
vein --version
```

Because the link points at the checkout, rebuilding with `blood build` updates
the program you run. If you prefer a private copy instead, install the built
binary there and copy it again after every rebuild:

```sh
install -m 0755 ~/src/vein/vein ~/.local/bin/vein
```

`~/.local/bin` must be on your `PATH` for the link to be found.

### Bash

Add this to `~/.bashrc` (or `~/.bash_profile` on systems that login through it):

```sh
export PATH="$HOME/.local/bin:$PATH"
```

Then load it in the current shell:

```sh
source ~/.bashrc
command -v vein
vein --version
```

### Fish

Add the directory with Fish's own path command:

```fish
fish_add_path ~/.local/bin
vein --version
```

`fish_add_path` persists the change for future sessions. If you prefer an
explicit variable, use `set -Ux PATH $HOME/.local/bin $PATH`, but the command
above is the idiomatic Fish way.

## 6. Use Vein

```sh
vein                      # unnamed buffer
vein hola.txt             # relative path, resolved from the current directory
vein ~/notes/hola.md      # absolute path after shell expansion
vein src/main.blood       # another relative path
```

- `vein file.txt` opens the file. If it does not exist, Vein opens an empty
  buffer for that path; the file is created when you save, not when you open
  it.
- `vein` with no argument starts an unnamed buffer. `Ctrl+S` asks for a path;
  `Alt+S` opens the same prompt from any buffer.
- Paths are interpreted by the shell and by Vein from the current working
  directory. `~` is normally expanded by the shell before Vein sees it.
- Saving writes a temporary file in the same directory, syncs it and renames it
  over the target. Existing permissions are kept and a final symlink is
  followed. A failed save leaves the target unchanged and shows an error in
  the footer.
- CRLF/LF line endings and a missing final newline are preserved on save.
- Binary files (NUL bytes) and invalid UTF-8 files are refused with an error;
  they are not modified.

## 7. Update and uninstall

### Update

Fetch the latest `linux` branch and rebuild. If you use the symbolic link,
no further installation step is needed:

```sh
cd ~/src/vein
git fetch origin
git switch linux
git pull --ff-only origin linux
blood build
vein --version
```

If you installed a copy instead of linking, copy the rebuilt binary to
`~/.local/bin/vein` again. Your notes, configuration and recovery journals are
not part of the repository and are not touched by a build or update.

### Uninstall

Remove the launcher and, if you installed it that way, the Blood compiler.
Only remove the Vein checkout if it contains nothing you want to keep; Vein
does not store your documents in the repository.

```sh
rm -f ~/.local/bin/vein
# Optional, only if you installed Blood this way and do not need it:
rm -f ~/.local/bin/blood
# Optional: remove the Vein source checkout after confirming you have no
# uncommitted work or personal files inside it.
```

Your personal files stay where they are. Vein's settings live under
`$VEIN_CONFIG_DIR`, `$XDG_CONFIG_HOME/vein` or `~/.config/vein`; journals and
recovery state live under `$VEIN_STATE_DIR`, `$XDG_STATE_HOME` or the usual
state directory. Removing those directories deletes settings and unsaved
recovery data, so back them up first if that matters. Uninstalling Vein never
deletes edited files.

## Troubleshooting

- `blood: command not found`: check `command -v blood` and the `PATH` entry for
  `~/.local/bin`.
- `vein: command not found`: check the symlink target and `command -v vein`.
- A loader error about `GLIBC_2.x`: build on a system with a compatible glibc,
  or use a newer build host; the binary is dynamically linked.
- The terminal panel does not start: confirm `/dev/ptmx` is available and a
  POSIX shell is available as `$SHELL` or `/bin/sh`.
- The interface looks cramped: use at least 40x10 cells, preferably 80x24.
  Diff dialogs adapt to the terminal width and use two footer rows when the
  shortcuts do not fit on one row.
- Mouse actions do not work: confirm `mouse` is not `false` in `settings.toml`
  and that your terminal supports the mouse protocol. Mouse wheel scrolling is
  available in dialogs when the terminal reports mouse events.
