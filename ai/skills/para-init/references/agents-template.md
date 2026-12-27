# Drive personal de Pedro

Documentos personales ordenados con PARA. Esta carpeta (`~/Drive`) y {{carpeta en la nube}} son la misma: lo que cambias aquí cambia en la web y en sus otros dispositivos.

- `0-inbox/`: la entrada para lo que llega por el celular, el iPad o Drive y Pedro quiere conservar. Es de paso y no lleva subcarpetas.
- `1-proyectos/<proyecto>/`: asuntos con un final definido. Al terminar, pasan a `4-archivo`. La lista de los activos, con meta, fecha límite, tareas y siguiente paso, es el tablero {{enlace al tablero de Notion}}; `1-proyectos/README.md` guarda los montos, contactos y detalles, que nunca van en el tablero.
- `2-areas/<area>/`: responsabilidades que no terminan. Cada una tiene un `README.md` con su documento vigente.
- `3-recursos/<tema>/`: material de consulta. Su índice es `3-recursos/README.md`.
- `4-archivo/`: lo terminado. Solo lectura, salvo que Pedro pida retomarlo. Su índice es `4-archivo/README.md`.

Los proyectos de código viven en `~/Documents/workspace`, con su propio `AGENTS.md`.

## Dónde buscar

| Si buscas | Abre |
|---|---|
| Qué está activo y qué sigue | {{enlace al tablero de Notion}} |
| Montos, contactos y detalles de un proyecto | `1-proyectos/README.md` |
| {{tema}} | `2-areas/{{area}}/README.md` |

## Cómo clasificar

La primera respuesta afirmativa decide:

1. ¿Tiene meta y fecha límite, y Pedro ya trabaja en ello? Proyecto, aunque pertenezca a un área.
2. ¿Descuidarlo trae consecuencias? Área.
3. ¿Sirve de consulta o interesa? Recurso.
4. ¿Terminó o ya no aplica? Archivo.

- En caso de duda entre dos, va en la más accionable: proyecto, área, recurso, archivo.
- Lo que no termina (un negocio, una marca, un software que mejora siempre) es un área. Dentro de ella, cada resultado concreto con fecha es un proyecto.
- Cada proyecto pertenece a un área, anotada en «Área» de su tarjeta. El área guarda el contexto que dura más que el proyecto.
- Un documento personal vigente vive en su área, aunque se haya usado en un trámite; el proyecto solo lo enlaza.
- Crea una carpeta cuando haya algo que guardar en ella.

## Antes de trabajar en un proyecto

Lee las dos cosas: el proyecto da el detalle y el área da el contexto.

1. Su tarjeta y sus tareas en el tablero, su sección en `1-proyectos/README.md` si la tiene, y la carpeta de «Archivos».
2. El `README.md` o `AGENTS.md` de su área.

Si Pedro pide comparar o combinar proyectos, áreas o recursos, lee así cada uno antes de responder.

## Manual de Pedro

{{enlace al manual en palabras simples, si existe}}. Actualízalo en la misma tarea en que cambie algo que Pedro ve o hace: las carpetas, cómo clasificar, dónde va cada cosa, un comando `para-*`, los pasos de la revisión o el respaldo. Después de cada versión nueva, reemplaza su copia en `3-recursos/manual-para/`. No lleva datos personales, montos ni información de clientes.

## Dónde va cada cosa

- Lo nuevo entra por tres puertas: `~/Downloads`, `~/Desktop` (las capturas de pantalla) y `0-inbox` (lo que llega por el celular, el iPad o Drive). Cada archivo sale de su puerta directo a su lugar final, en la revisión semanal o cuando Pedro lo pida.
- `0-inbox` se sube a la nube. Las contraseñas y lo confidencial de clientes se bajan en la Mac, a `~/Downloads`; las fotos y videos personales van a {{colección de fotos}}.
- Lo que otra persona comparte por Drive se guarda en `0-inbox` como copia, para que no se pierda si el dueño lo borra. Va como acceso directo si es una carpeta, un documento que el dueño sigue editando o un video pesado; en la revisión se decide si el video se baja al disco externo. «Compartidos conmigo» es ruido: solo cuenta lo que Pedro puso en `0-inbox`.
- Documentos personales: aquí. Código y trabajo de clientes: `~/Documents/workspace`.
- Lo pesado (videos, cursos): {{disco externo}}, con las mismas carpetas PARA.

## Nombres

Minúsculas, palabras separadas por guiones, sin espacios, acentos ni signos.

- Con fecha: `aaaa-mm-dd-tipo-emisor-detalle.ext`. La fecha es la del documento, no la de descarga.
- Periodos: `2026-03-quincena-2-recibo-nomina.pdf`.
- Sin fecha: `tipo-tema-detalle.ext`.
- Una factura y su `.xml` llevan el mismo nombre.
- Varias partes del mismo documento terminan en `-01`, `-02`.

Si el contenido no dice qué es un archivo o de cuándo es, pregúntale a Pedro.

## Cambios

- Antes de renombrar, mover o borrar varios archivos, muestra a Pedro la lista «antes → después» y espera su aprobación. Guarda el registro en `~/Documents/registro-organizacion-drive/`.
- Las contraseñas, los `.env` y el material confidencial de clientes se quedan fuera de Drive.
- Cuando llegue un documento que reemplaza al vigente, actualiza el `README.md` de su área.
- Si cambias una regla general de este archivo, cámbiala también en `~/dotfiles/ai/skills/para-init/references/agents-template.md`, sin datos personales.
