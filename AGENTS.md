# Vein

Este es un paquete Blood (`package.blood` + archivos `.blood`).
Run `blood guide` for syntax/laws, `blood guide std` for typed stdlib signatures, and `blood guide list` for all topics.
Run `blood check` and `blood test` after edits (both auto-sync disk).

## Qué es Vein

Vein es un editor de terminal tan sencillo como `micro`, con una interfaz
bonita que se descubre sola, sin memorizar atajos. Escrito en Blood
(`github.com/anomalyco/blood`).

Filosofía:
- Simple: pocas funciones, fáciles de entender y usar.
- Rápido: respuesta inmediata en terminales normales.
- Pocas dependencias: usar `std` y `pkg/` antes de escribir código nuevo.
- Interfaz clara: las acciones se ven en pantalla; los atajos se aprenden solos.

## Blood

- Versión fijada: `blood 0.0.28` (`#de7e0ab5`).
- Comandos:
  - `blood test` — bucle de edición.
  - `blood check` — tipos y ownership.
  - `blood lint` — soundness, estilo y código muerto.
  - `blood build` — binario (en ramas con binario).
  - `blood guide [tema]`, `blood map`, `blood show` — consultar APIs.

## Ramas

- `main`: núcleo común. Nunca lleva código de sistema operativo.
- `linux`: `main` + capa Linux. Binario sin empaquetar.
- Windows: posible en el futuro; por ahora fuera del proyecto.

`main` se fusiona hacia `linux`. NUNCA al revés.
Las ramas `feature/*` salen de `main`; las específicas de Linux salen de
`linux`, y se fusionan a la misma rama.

## Idioma

- Respuestas al usuario, planes y explicaciones: en español.
- `README.md`, mensajes de commit, comentarios del código y textos del
  programa: en inglés.
- El resto de documentos (`docs/*.md`, `WORKFLOW.md`, `ROADMAP.md`,
  `AGENTS.md`, `.agents/SKILLS.md`) pueden estar en español.
- Commits: conventional commits en inglés (`feat:`, `fix:`, `docs:`, `test:`,
  `chore:`, `refactor:`).

## Ahorro de tokens

- Antes de leer un archivo entero, usar `blood map` y `blood show`.
- Leer solo lo necesario (rangos de líneas, símbolos).
- Responder en español, breve y directo.
- No inventar APIs: verificar con `blood guide` o `blood map`.

## Cuándo leer qué

- `WORKFLOW.md`: antes de proponer una idea, abrir una rama, fusionar,
  hacer una release o reportar un bug de Blood.
- `docs/IDEAS.md`: estado de las ideas y qué ya ofrece `micro`.
- `docs/UI.md`: bocetos y reglas de interfaz.
- `docs/ARQUITECTURA.md`: qué va en `main` y qué en `linux`.
- `.agents/skills/vein-ui/SKILL.md`: antes de cambiar la interfaz.
- `.agents/skills/blood/SKILL.md`: antes de escribir o cambiar código Blood.
- `.agents/skills/security-audit/SKILL.md`: antes de una auditoría de
  seguridad y antes de cada release.
- `.agents/SKILLS.md`: origen, commit y notas de las skills.
