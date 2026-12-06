# Código de los resúmenes

Así se hicieron los videos de este repo. Cada video es un proyecto de [HyperFrames](https://hyperframes.dev) (HTML que se renderiza a video).

- `tools/`: la línea de producción. Baja la grabación de Zoom, arma el guion, genera la voz, revisa la privacidad con OCR, renderiza y publica. Empieza por `tools/LEEME.md`.
- `sesiones/<id>/`: el guion (`guion.json`) y los proyectos de cada video: `video-corto` (1 min), `video-largo` (5 min) y `video-paso` (paso a paso), cada uno con su versión `-sinvoz`.

No incluye las grabaciones de Zoom, las transcripciones, los recortes de clase, la música ni las listas de nombres de alumnos: tienen datos de los alumnos y se quedan en la computadora del instructor. Para renderizar un proyecto hacen falta esos recursos en `assets/`.

Los videos terminados están en [Releases](https://github.com/davrv93/jmd-resumenes/releases).
