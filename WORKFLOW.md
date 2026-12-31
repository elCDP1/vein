# WORKFLOW de Vein

Reglas de trabajo del proyecto. Antes de empezar una tarea, revisar la sección que aplique.

## 1. Ideas y aprobación

Toda función nueva empieza como idea, no como código. Para proponer una idea, escribir:

- **Problema:** qué duele o falta hoy.
- **Propuesta:** qué se hace, en 1-3 frases.
- **Alcance:** qué entra y qué queda fuera.
- **Criterio de aceptación:** cómo se sabe que está terminada (comportamiento observable).

El usuario aprueba la idea antes de escribir código. No se empieza una rama sin aprobación.
Las ideas en estudio viven en `docs/IDEAS.md`.

## 2. Ramas

- `main`: núcleo común. Nunca lleva código de sistema operativo.
- `linux`: `main` + capa Linux. Produce un binario sin empaquetar.
- Windows queda fuera por ahora; es posible en el futuro.

Reglas:
- Las ramas `feature/*` salen de `main`.
- Las funciones específicas de Linux salen de `linux` y se fusionan a `linux`, nunca a `main`.
- `main` se fusiona hacia `linux`. NUNCA al revés.
- Ramas cortas: una idea por rama, cerrar al fusionar.

## 3. Ciclo de trabajo

1. Crear rama: `git switch -c feature/<nombre>` (desde `main`), o desde `linux` si es de plataforma.
2. Editar el código.
3. Probar en bucle: `blood test` (revisa el código alcanzado; puede saltar `main()` sin probar).
4. Antes de pedir fusión:
   - `blood check`
   - `blood lint`
   - `blood build` solo en ramas con binario (`linux`, o si el cambio afecta al binario).
5. Pedir revisión del usuario y fusionar.

No dejar archivos temporales ni código muerto. Los tests nuevos van con el cambio.

## 4. Sincronizar ramas

- Actualizar `main` en local y fusionar `main` en `linux`:
  ```
  git switch linux && git merge main
  ```
- Las ramas `feature/*` se actualizan con `git rebase main` (o `merge main` si ya se compartieron).
- No fusionar `linux` hacia `main`: si un cambio de plataforma parece del núcleo, moverlo a una rama desde `main` y fusionarlo a `linux`.
- Antes de fusionar en `linux`, comprobar que el cambio llega limpio y sin arrastrar archivos de la capa Linux a `main`.

## 5. Conflictos

- Resolver en la rama que se actualiza, no en `main`.
- En `main` no debe aparecer ningún archivo ni `if` de plataforma; si un conflicto lo pide, separar el código común.
- Tras resolver: `blood check`, `blood lint` y `blood test` antes de cerrar el merge.
- No usar `--force` ni reescribir ramas ya compartidas.

## 6. Verificar cada plataforma

- `main`: `blood check`, `blood lint`, `blood test`.
- `linux`: además `blood build`, y ejecutar el binario resultante (`--version`, abrir y salir).
- Si no se pudo probar algo, decirlo en el resumen.
- Windows no se trabaja por ahora.

## 7. Reutilizar antes de reimplementar

- Antes de escribir una función auxiliar, buscar con `blood pkg search <palabra>` y `blood map --sig 'std.*<palabra>*'`, y revisar `pkg/` del repo Blood y `.agents/skills/blood/SKILL.md` (lista "Already Exists").
- Usar `std` y paquetes oficiales antes de código propio.
- Verificar firmas con `blood show` o `blood map`; no inventar APIs.
- Si falta algo en `std` o en un paquete, se puede proponer como idea o usar helper local mínimo.

## 8. Looks, UI y TUI

- Antes de escribir UI de terminal, leer `blood guide ui`, `docs/UI.md` y `.agents/skills/vein-ui/SKILL.md`, y revisar los paquetes `pkg/terminal` / `pkg/tui`.
- No reimplementar entrada de teclado, estilos ni búfer de pantalla si ya existen.

## 9. Auditoría de seguridad antes de cada release

- Antes de una release, leer `.agents/skills/security-audit/SKILL.md` y `DIFF-REVIEW.md`.
- Revisar los cambios desde la última release (revisión de diff) y, si el usuario lo pide, auditoría completa.
- Registrar hallazgos y su corrección. No publicar la release con hallazgos altos sin resolver o aceptar.
- En Freebuff no hay subagentes ni tool multiplataforma: revisar en la propia sesión o acordar con el usuario el modo.

## 10. Idioma y commits

- Respuestas al usuario, planes y explicaciones: en español.
- `README.md`, mensajes de commit, comentarios del código y textos del
  programa (cadenas visibles): en inglés.
- El resto de documentos puede estar en español.
- Mensajes de commit: conventional commits en inglés (`feat:`, `fix:`,
  `docs:`, `test:`, `chore:`, `refactor:`), en imperativo y una línea de
  resumen; el cuerpo explica el porqué si hace falta.

## 11. Bugs de Blood

Si algo parece un bug del compilador, de `std` o de una herramienta de Blood:

1. Crear una reproducción mínima (archivo `.blood` o comando más pequeño).
2. Anotar versión (`blood --version`), SO, comando y salida.
3. Avisar al usuario y no publicar nada (issues, commits en repos externos, releases).
4. Si bloquea la tarea, seguir con lo demás y avisar.
