import math
import numpy as np
import cv2

# Cofre del tesoro en pixel art morado. Cada letra es un color (BGR) y "." es transparente.
COFRE = [
    "...kkkkkkkkkkkkk...",
    "..kWWWWWWWWWWWWWk..",
    ".kWWmWWWWWWWWWmWWk.",
    ".kwwmwwwwwwwwwmwwk.",
    "kwwwmwwwwwwwwwmwwwk",
    "kmmmmmmmMMMmmmmmmmk",
    "kcccccckMlMkcccccck",
    "kmmmmmmkMlMkmmmmmmk",
    "kWWWmWWkMMMkWWmWWWk",
    "kwwwmwwwkkkwwwmwwwk",
    "kWWWmWWWWWWWWWmWWWk",
    "kwwwmwwwwwwwwwmwwwk",
    "kWWWmWWWWWWWWWmWWWk",
    "kwwwmwwwwwwwwwmwwwk",
    "kmmmmmmmmmmmmmmmmmk",
    ".kkkkkkkkkkkkkkkkk.",
]
PALETA = {
    "k": (36, 9, 18),      # contorno   #120924
    "w": (119, 53, 74),    # madera     #4a3577
    "W": (176, 74, 107),   # madera luz #6b4ab0
    "m": (216, 123, 157),  # metal      #9d7bd8
    "M": (255, 182, 205),  # metal luz  #cdb6ff
    "l": (255, 125, 199),  # cerradura  #c77dff
    "c": (255, 230, 240),  # luz que se escapa por la tapa #f0e6ff
}
ESCALA = 2


def dibujar_cofre(img, x, y, tam):
    """Dibuja el cofre centrado dentro de un cuadrado de tam x tam con esquina en (x, y)."""
    alto, ancho = len(COFRE) * ESCALA, len(COFRE[0]) * ESCALA
    ox, oy = x + (tam - ancho) // 2, y + (tam - alto) // 2 + 1
    for fila, linea in enumerate(COFRE):
        for col, letra in enumerate(linea):
            if letra in PALETA:
                px, py = ox + col * ESCALA, oy + fila * ESCALA
                img[py:py + ESCALA, px:px + ESCALA] = PALETA[letra]


_MASCARA = {}


def _mascara_brillo(tam, borde):
    # Halo suave alrededor del cofre: su silueta difuminada, más fuerte en la rendija de luz
    if tam not in _MASCARA:
        lado = tam + 2 * borde
        m = np.zeros((lado, lado), np.float32)
        dibujo = np.zeros((lado, lado, 3), np.uint8)
        dibujar_cofre(dibujo, borde, borde, tam)
        m[dibujo.any(axis=2)] = 0.6
        m[(dibujo == PALETA["c"]).all(axis=2)] = 1.6
        m = cv2.GaussianBlur(m, (0, 0), borde / 2.2)
        m = m / m.max()
        silueta = dibujo.any(axis=2)
        m[silueta] *= 0.12                                   # el halo va alrededor, no tapa el dibujo
        m[(dibujo == PALETA["c"]).all(axis=2)] = 0.9         # salvo la rendija, que sí resplandece
        _MASCARA[tam] = m
    return _MASCARA[tam]


def brillo(img, x, y, tam, t):
    """Halo que late y destellos que giran alrededor del cofre según el tiempo t (segundos)."""
    borde = 22
    fase = (math.sin(t * 3.2) + 1) / 2
    m = _mascara_brillo(tam, borde) * (0.35 + 0.45 * fase)
    x0, y0 = x - borde, y - borde
    H, W = img.shape[:2]
    a0, b0 = max(0, -y0), max(0, -x0)
    a1, b1 = min(m.shape[0], H - y0), min(m.shape[1], W - x0)
    zona = img[y0 + a0:y0 + a1, x0 + b0:x0 + b1].astype(np.float32)
    luz = np.array([255, 160, 215], np.float32)  # lila brillante (BGR)
    zona += m[a0:a1, b0:b1, None] * luz
    img[y0 + a0:y0 + a1, x0 + b0:x0 + b1] = np.clip(zona, 0, 255).astype(np.uint8)
    # destellos en forma de cruz que orbitan
    cx, cy = x + tam // 2, y + tam // 2
    for i in range(3):
        ang = t * 1.6 + i * 2.1
        r = tam * 0.62 + 3 * math.sin(t * 2 + i)
        sx, sy = int(cx + math.cos(ang) * r), int(cy + math.sin(ang) * r * 0.8)
        k = 1 + int(2 * (math.sin(t * 5 + i * 1.7) + 1) / 2)
        color = (255, 240, 250)
        cv2.rectangle(img, (sx - k, sy), (sx + k, sy), color, -1)
        cv2.rectangle(img, (sx, sy - k), (sx, sy + k), color, -1)
