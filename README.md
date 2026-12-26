# Proyecto Gym

Registro de entrenamiento con sugerencia explicable de la próxima sesión (doble progresión, modo hipertrofia).

Hecho con Python, SQLite y Streamlit. En el teléfono corre con [stlite](https://github.com/whitphx/stlite) desde GitHub Pages: https://matenilg.github.io/proyecto-gym/

## Mapa de carpetas

```
Proyecto-Gym/
├── progresion.py          Regla de progresión: lógica pura, sin interfaz ni base de datos.
├── db.py                  Base de datos SQLite: tablas, guardar y leer.
├── unidades.py            Conversión kg <-> lb.
├── configuracion.py       Configuración REAL: modo hipertrofia y mis ejercicios.
├── datos_ejemplo.py       Datos INVENTADOS para probar; crea ejemplo.db.
├── tests/
│   ├── test_progresion.py   Pruebas de la regla de progresión (pytest).
│   ├── test_db.py           Pruebas de la base de datos (usa una base en memoria).
│   ├── test_configuracion.py Pruebas de la configuración y de kg <-> lb.
│   └── test_datos_ejemplo.py Cada escenario de ejemplo da la sugerencia esperada.
├── docs/
│   └── index.html         Página que publica GitHub Pages (por ahora, la prueba de stlite).
│
├── PROYECTO.md            Objetivo, fases, reglas, decisiones y pendientes.
├── CLAUDE.md              Instrucciones para trabajar con Claude Code.
├── README.md              Este archivo.
├── requirements.txt       Librerías del proyecto con versión fija.
├── pytest.ini             Configuración de las pruebas.
├── .gitignore             Lo que Git no sube.
│
│   Solo en el PC (no se suben a GitHub):
├── Aprendizajes.md        Bitácora personal de lo aprendido.
├── ejemplo.db             Base con datos inventados (se regenera con datos_ejemplo.py).
├── .venv/                 Entorno virtual con Python y las librerías.
├── .git/                  Historial de Git.
├── __pycache__/           Generada por Python. No se abre ni se edita.
└── .pytest_cache/         Generada por pytest. No se abre ni se edita.
```

Próximamente (Fase 1): la app de Streamlit.

## Comandos

```
.venv\Scripts\python.exe -m pytest -v        # correr las pruebas
.venv\Scripts\python.exe datos_ejemplo.py    # regenerar ejemplo.db y ver sus sugerencias
```
