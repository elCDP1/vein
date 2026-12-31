# Skills instaladas

Copias reales (`cp -rL`), sin symlinks. Revisadas antes de usar.

## blood

- Origen: `~/.blood/toolchains/v0.0.28/share/skill/` (skill de la toolchain local de Blood).
- Versión: `0.0.28` (`.version`).
- Referencia de comparación: `github.com/anomalyco/blood`, rama por defecto, commit `625d71bf7b6ad5b1fa9f9bbfedab346d34f6f8bb`.
- Contenido: `SKILL.md`, `references/{language,errors,packages,traps}.md`, `examples/`, `pkg.sig`, `std.sig`.
- Nota: la copia de la toolchain difiere de `skills/blood` del repo en el commit de arriba (texto de `SKILL.md` y `references/`; la toolchain añade `pkg.sig`, `std.sig` y `.version`). Se usa la de la toolchain porque coincide con la versión fijada `0.0.28`.

## vein-ui (propia)

- Origen: creada para Vein en `.agents/skills/vein-ui/SKILL.md`.
- Contenido: reglas breves para construir la interfaz (identidad, `pkg/tui`, colores, atajos, terminales pequeñas, pruebas).
- Se apoya en `docs/UI.md` y `docs/ARQUITECTURA.md`.

## security-audit

- Origen: `github.com/cloudflare/security-audit-skill`, ruta `skills/security-audit/`.
- Commit: `ff8913ca900023b4b50b7d0db54fb9c321d7d29f`.
- Scripts Node (`.cjs`) más `delegate/omp-source.py`. Probado `node advise.cjs --repo .` con Node v26.15.0: funciona.

## Observaciones para Freebuff

- `blood` SKILL.md necesita Clang 16+ para compilar. `blood new` genera su plantilla.
- `security-audit` es multi-agente. `delegate/run-agents.cjs` solo lanza otros agentes (`opencode`, `claude`, `codex`, `agy`, `copilot` o `--harness command`); Freebuff no tiene ninguno de esos por defecto. Sin subagentes propios, el modo completo (unidad, cross-unit, ciclo de vida) no se puede delegar tal cual; usar modo guía o revisión de diff en la propia sesión, o `--harness command` con aprobación del usuario.
- `deps/scan-deps.cjs` consulta la red (OSV) solo con `--yes` tras aprobación del usuario.
- `delegate/omp-source.py` necesita Python y es para OMP (no aplica en Freebuff).
- `advise.cjs` avisa de que no detecta contenedor/VM; recomienda ejecutar auditorías en un contenedor desechable.
- `diff-review` no ejecuta código del objetivo; el modo unidad tampoco. Las reglas de sandbox obligan en el modo de 6 fases.
