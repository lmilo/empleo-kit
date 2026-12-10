# empleo-kit

**[Read in English](README.md)**

Generador de hojas de vida que pasan los filtros ATS, con búsqueda y postulación **asistida** en
portales de empleo de Latinoamérica. Viene como plugin de Claude Code más utilidades en Python.

- **Portal por defecto:** Computrabajo. También Magneto, elempleo y el Servicio Público de Empleo.
- **Cualquier rubro:** transporte, logística, ventas, administrativo, salud, tecnología,
  construcción, servicios generales y call center. Cada uno tiene su ficha, con palabras clave
  ATS, términos de búsqueda y preguntas de filtro frecuentes.
- **Con aprobación humana:** el agente prepara cada postulación y la persona pulsa el envío final. Sin
  bots, sin saltar CAPTCHAs y sin datos inventados.

Parte de un problema común en la contratación operativa: hojas de vida con tablas, foto y datos
personales que los filtros ATS leen en desorden o descartan. Las lecciones de usarlo en portales
reales quedaron escritas en las skills y en el adaptador de cada portal.

## Antes y después
Las dos hojas de vida son del mismo candidato **ficticio**. El chequeo es el de la propia CLI
(`empleo-kit ats … --rubro operativo-transporte`).

| Antes (HV típica) | Después (empleo-kit, ES) |
|---|---|
| <img src="ejemplos/conductor-c2/antes-es.png" alt="Antes: dos columnas en una tabla, foto, cédula" width="360"> | <img src="ejemplos/conductor-c2/hv-es.png" alt="Después: una página, una columna, legible para ATS" width="360"> |
| 2 páginas · 1 tabla · 50 % de palabras clave · 4 alertas (cédula, estado civil, fecha de nacimiento, referencias familiares) | 1 página · 0 tablas · 90 % de palabras clave · sin alertas |

Archivos: [antes (PDF)](ejemplos/conductor-c2/antes-es.pdf) · después: [ES (PDF)](ejemplos/conductor-c2/hv-es.pdf) · [EN (PDF)](ejemplos/conductor-c2/hv-en.pdf)

<img src="ejemplos/conductor-c2/hv-en.png" alt="HV de ejemplo (inglés)" width="380">

## Cómo funciona
1. **`candidato.yaml` es la fuente única.** Guarda los hechos de la persona, sus preferencias y
   las respuestas de filtro *confirmadas*.
2. **La CLI en Python** genera la hoja de vida en DOCX y PDF, de 1 página, en español o en inglés.
   Luego la revisa como la leería un ATS: cobertura de palabras clave, número de páginas, tablas,
   contacto legible y datos sensibles. También lleva el registro de postulaciones en CSV.
3. **El plugin de Claude Code** orquesta el resto con la sesión del candidato en su Chrome:
   - actualiza el perfil del portal;
   - busca a un ritmo prudente y ordena las ofertas por encaje;
   - guarda favoritos y presenta una lista corta;
   - prepara las postulaciones que la persona eligió, respondiendo las preguntas de filtro solo con
     datos confirmados;
   - verifica cada envío y hace el seguimiento.

```
skills/      empleo (orquestador) · hoja-de-vida · actualizar-perfil · buscar-ofertas · postular
agents/      analista-ofertas: puntúa ofertas sin navegador
portales/    un adaptador por portal: URLs, filtros, selectores y trampas; cada dato marcado como
             verificado o «por verificar»
rubros/      9 fichas por familia de cargos, con palabras clave ES/EN
src/         Python: esquema, render de la HV, chequeo ATS, registro y CLI
```

## Instalación
Requisitos: [uv](https://docs.astral.sh/uv/), LibreOffice (`soffice`) y poppler-utils (`pdftotext`, `pdfinfo`).

```bash
# Plugin de Claude Code
/plugin marketplace add lmilo/empleo-kit
/plugin install empleo-kit@empleo-kit

# CLI
git clone https://github.com/lmilo/empleo-kit && cd empleo-kit && uv sync
uv run empleo-kit init "Ana Pérez"                       # → datos/ana-perez/candidato.yaml (ignorado por git)
uv run empleo-kit hv datos/ana-perez/candidato.yaml --lang es
uv run empleo-kit ats "datos/ana-perez/hv/HV Ana Pérez - ES.pdf" --rubro administrativo
```

Luego pídele a Claude algo como: *«Organiza la hoja de vida de Ana que está en Descargas y busca
ofertas de auxiliar administrativa en Medellín, contrato indefinido, mínimo 2,5 M».* Para navegar
necesita la extensión **Claude in Chrome**, con la sesión del candidato abierta en el portal.

## Uso responsable
empleo-kit trabaja **para una persona, en su propia cuenta**. No es una herramienta de
postulación masiva.
- **Tú mantienes el control.** Nada se edita ni se sube sin el sí de la persona. Las postulaciones
  se preparan una a una y **tú pulsas el envío final**; no hay modo masivo. Luego cada envío se
  verifica en el portal.
- **Revisa los términos de cada portal.** Algunos restringen las acciones automatizadas o
  asistidas, y cumplirlos es responsabilidad tuya: donde un portal lo prohíba, usa empleo-kit solo
  para buscar y armar la hoja de vida, y envía tú a mano.
- **Despacio y en serie.** Una petición a la vez, con 1–2 s de pausa y unas 100 por búsqueda como
  máximo. Ante un 403 o un CAPTCHA se detiene y espera; nunca resuelve ni evade CAPTCHAs, crea
  cuentas ni escribe contraseñas.
- **Sin datos inventados** en la hoja de vida ni en las preguntas de filtro, y sin datos
  personales reales en el repositorio (`datos/` lo ignora git y un test lo garantiza).
- No sirve para spam, para postular por quien no lo pidió ni para rastrear portales a escala.

## Reglas
Lee [docs/es/etica.md](docs/es/etica.md):
- solo la verdad;
- aprobación humana para cada cambio;
- privacidad;
- un ritmo prudente de peticiones;
- respeto por los términos de cada portal.

Los datos reales van en `datos/`, que git ignora, y hay un test que lo garantiza.

## Documentación
- [Flujo](docs/es/flujo.md)
- [Agregar un portal](docs/es/agregar-portal.md)

## Contribuir
Los adaptadores mejoran con el uso. Cuando confirmes un dato «por verificar» en un uso real,
actualiza el adaptador y abre un PR. Nunca incluyas datos de candidatos en un PR.

MIT © 2026 lmilo
