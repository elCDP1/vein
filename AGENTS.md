# Vein

Este es un paquete Blood (`package.blood` + archivos `.blood`).
Run `blood guide` for syntax/laws, `blood guide std` for typed stdlib signatures, and `blood guide list` for all topics.
Run `blood check` and `blood test` after edits (both auto-sync disk).

## Qué es Vein

Vein es un editor de terminal inspirado en `micro`, escrito en Blood
(`github.com/anomalyco/blood`).

Filosofía:
- Simple: pocas funciones, fáciles de entender y usar.
- Rápido: respuesta inmediata en terminales normales.
- Pocas dependencias: usar `std` y `pkg/` antes de escribir código nuevo.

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
- `windows`: `main` + capa Windows. `.exe` e instalador (Inno Setup).
  Windows es experimental en Blood: nada se da por probado sin ejecutarlo en Windows.

`main` se fusiona hacia `linux` y `windows`. NUNCA al revés.
Las ramas `feature/*` salen de `main`; las específicas de SO salen de
`linux` o `windows`, y se fusionan a la misma rama.

## Ahorro de tokens

- Antes de leer un archivo entero, usar `blood map` y `blood show`.
- Leer solo lo necesario (rangos de líneas, símbolos).
- Responder en español, breve y directo.
- No inventar APIs: verificar con `blood guide` o `blood map`.

## Cuándo leer qué

- `WORKFLOW.md`: antes de proponer una idea, abrir una rama, fusionar,
  hacer una release o reportar un bug de Blood.
- `.agents/skills/blood/SKILL.md`: antes de escribir o cambiar código Blood.
- `.agents/skills/security-audit/SKILL.md`: antes de una auditoría de
  seguridad y antes de cada release.
- `.agents/SKILLS.md`: origen, commit y notas de las skills.
