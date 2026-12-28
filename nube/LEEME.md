# Trabajo en la nube de Claude

La nube (claude.ai/code, también desde el celular) se usa solo para **ensamblar**: hacer pendientes ya
definidos en `PROYECTO.md`. Las decisiones y el diseño se conversan en el PC.

- `preparar.sh`: instala las librerías de Python y npm al iniciar cada sesión en la nube. Usa el Chromium que ya
  trae la máquina. Para que corra solo, hay que configurarlo como script de preparación del entorno.
- `aprendizajes_pendientes.md`: el **buzón**. En la nube, cada tarea deja aquí su entrada de aprendizaje,
  porque `Aprendizajes.md` no se sube a GitHub. Al volver al PC se pasa a `Aprendizajes.md` y se borra.
  ⚠️ El repositorio es público y el historial de Git guarda todo: aquí va **solo contenido técnico**,
  nunca datos personales.
