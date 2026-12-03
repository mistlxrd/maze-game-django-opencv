# Purple Adventure (maze-game-django-opencv)

Juego hecho con Django y OpenCV. F, estudiante de informática, sale del hospital con un efecto adverso del ciprofloxacino (iantinopsia): ve todo morado. Entre capítulo y capítulo hay un laberinto que se genera al azar y que dibuja el servidor: el navegador no pinta nada, cada vez que apretas una tecla el servidor arma la imagen con OpenCV y te la devuelve (el tiempo del juego está "discretizado").

![Selección de personaje](docs/seleccion.png)
![Laberinto](docs/laberinto.png)

## Cómo levantarlo

Necesitas Docker (funciona igual en Windows, Linux y macOS). En la carpeta del proyecto:

```
docker compose up -d --build
```

Eso es todo: al arrancar, el contenedor corre solo `migrate`, carga los personajes (`poblar_personajes.py`) y levanta el servidor. Entra a **http://localhost:8000**.

- La base de datos (PostgreSQL) solo se usa dentro de Docker, así no choca con un PostgreSQL que ya tengas instalado.
- Si quieres correrlo sin Docker: instala `requirements.txt`, ten un PostgreSQL local con usuario `alumno` / clave `ldp` (o define `DATABASE_URL`) y corre `python manage.py migrate`, `python poblar_personajes.py` y `python manage.py runserver`.

## Cómo se juega

1. **Inicio** (`/`): ENTER para empezar.
2. **Selección**: F o el Profe. Si eliges al Profe, revisas tareas en el aula virtual… hasta que abres la de F y el juego te mete adentro como F.
3. **Laberinto**: W A S D. Llega al tesoro (abajo a la derecha) para pasar al capítulo.
4. **Capítulos** (ESPACIO / ENTER / clic para avanzar):
   - **Cap. 1 – Camilla**: despiertas en el hospital, sales y te asalta un pastero (pelea 1P + pelea por turnos; ojo con el *antenazo*).
   - **Cap. 2 – El paradero**: el teléfono con una cuenta atrás, el paradero y la micro. Tu decisión cambia diálogos del Cap. 3.
   - **Cap. 3 – El almacén**: compras agua y peleas contra 3 a la vez (beat 'em up 2.5D). J golpe, K patada, L contraataque. Combo secreto: **↓ ↓ ↓ ← →**.
   - **Cap. 4 – La reja**: chateas con tu mamá **escribiendo** (contarle la verdad o mentirle cambia qué sabes), decides si le das agua al perro y abres la reja con el teclado (pistas tipo Mastermind).
   - **Cap. 5 – La tarea (final)**: entras a casa, buscas el interruptor con la linterna, sirves medio vaso de agua para la pastilla, en el baño te llega el recordatorio y en tu pieza prendes el PC y **escribes el código** (`print("tarea")`). Si no te sale te va dando pistas; al entregarla, la cámara se mete en la pantalla y vuelves al inicio.

## Cómo funciona el laberinto

Cuadrícula de 18 x 9 celdas de 60 px (imagen de 1080 x 540). Cada celda es un nodo y cada pared entre vecinas una arista. Se genera con **DFS aleatorio** (recursive backtracker) en `backend/generar_imagen/Laberinto.py`: parte en (0,0), baraja las 4 direcciones, rompe la pared hacia un vecino no visitado y retrocede cuando no quedan. El resultado es un árbol: siempre hay exactamente un camino al tesoro. Las paredes se guardan en la tabla `Pared`.

Los choques se resuelven como rectángulos con min/max: si el personaje se va a meter en una pared, queda justo al lado en vez de cancelar el movimiento.

## Archivos importantes

| Archivo | Qué hace |
|---|---|
| `backend/generar_imagen/Laberinto.py` | genera el laberinto, lo dibuja y resuelve los choques |
| `backend/views.py` | arma cada frame del laberinto, capítulos y progreso |
| `backend/templates/inicio.html` | pantalla de título |
| `backend/templates/profe_revisando.html` | la escena del Profe |
| `backend/templates/capitulo_N.html` | cada capítulo (canvas 320x180 pixel art) |
| `poblar_personajes.py` | carga F y el Profe en la base de datos |

## Tecnologías

Python, Django, OpenCV, NumPy, PostgreSQL, Docker Compose, HTML/CSS/JS (Canvas + Web Audio).
