# Purple Adventure (maze-game-django-opencv)

F, estudiante de informática, despierta en un hospital y algo no anda bien: todo se ve **morado**. Lo único que quiere es llegar a su casa. Pero el camino es largo, la noche es rara… y hay algo pendiente que se le está olvidando.

Una aventura corta en pixel art entre laberintos y capítulos, hecha con Django y OpenCV. Se juega mejor con audífonos. 🎧

![Pantalla de inicio](docs/inicio.png)
![Laberinto](docs/laberinto.png)

## Cómo levantarlo

Necesitas Docker (funciona igual en Windows, Linux y macOS). En la carpeta del proyecto:

```
docker compose up -d --build
```

Eso es todo: al arrancar, el contenedor corre solo `migrate`, carga los personajes (`poblar_personajes.py`) y levanta el servidor. Entra a **http://localhost:8000**.

- La base de datos (PostgreSQL) solo se usa dentro de Docker, así no choca con un PostgreSQL que ya tengas instalado.
- Si quieres correrlo sin Docker: instala `requirements.txt`, ten un PostgreSQL local con usuario `alumno` / clave `ldp` (o define `DATABASE_URL`) y corre `python manage.py migrate`, `python poblar_personajes.py` y `python manage.py runserver`. En macOS sin Docker se necesita macOS 15 o superior (por OpenCV); con Docker funciona en cualquier Mac, Intel o Apple Silicon.

## Cómo se juega

Elige personaje y llega al tesoro del laberinto con **W A S D**. Cada laberinto abre un capítulo: avanza con **ESPACIO / ENTER / clic**. Hay decisiones, peleas, cosas que escribir… y un combo secreto que no vamos a contar.

## Cómo funciona el laberinto

Cuadrícula de 18 x 9 celdas de 60 px (imagen de 1080 x 540). Cada celda es un nodo y cada pared entre vecinas una arista. Se genera con **DFS aleatorio** (recursive backtracker) en `backend/generar_imagen/Laberinto.py`: parte en (0,0), baraja las 4 direcciones, rompe la pared hacia un vecino no visitado y retrocede cuando no quedan. El resultado es un árbol: siempre hay exactamente un camino al tesoro. Las paredes se guardan en la tabla `Pared`.

Los choques se resuelven como rectángulos con min/max: si el personaje se va a meter en una pared, queda justo al lado en vez de cancelar el movimiento.

## Archivos importantes

| Archivo | Qué hace |
|---|---|
| `backend/generar_imagen/Laberinto.py` | genera el laberinto, lo dibuja y resuelve los choques |
| `backend/generar_imagen/Tesoro.py` | el cofre del tesoro en pixel art y su brillo |
| `backend/views.py` | arma cada frame del laberinto, capítulos y progreso |
| `backend/templates/inicio.html` | pantalla de título |
| `backend/templates/profe_revisando.html` | la escena del Profe |
| `backend/templates/capitulo_N.html` | cada capítulo (canvas 320x180 pixel art) |
| `poblar_personajes.py` | carga los personajes (F, el Profe y "?") en la base de datos; para sumar más, agregar una línea a `PERSONAJES` |

## Tecnologías

Python, Django, OpenCV, NumPy, PostgreSQL, Docker Compose, HTML/CSS/JS (Canvas + Web Audio).
