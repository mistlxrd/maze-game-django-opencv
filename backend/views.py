from django.shortcuts import render, get_object_or_404, redirect
from backend.models import Personaje, PersonajeSeleccionado, Pared
from django.http import HttpResponse, JsonResponse
from django.views.decorators.http import require_GET, require_POST
from backend.generar_imagen.Jugador import Jugador
from backend.generar_imagen.Laberinto import Laberinto, CELDA_W, CELDA_H, COLS, FILAS
from backend.generar_imagen import Tesoro

import os
import time
from pathlib import Path
import numpy as np
import json
import cv2
from django.conf import settings
from django.template.loader import get_template
from django.template import TemplateDoesNotExist

# El tamaño de la imagen sale de la cuadrícula del laberinto (18 x 9 celdas de 60 px = 1080 x 540)
W = COLS * CELDA_W
H = FILAS * CELDA_H
# Rutas absolutas desde la carpeta del proyecto: no dependen de desde dónde se lance el servidor
BASE_DIR = Path(settings.BASE_DIR)
TAM_PERSONAJE = 38
MARGEN = 13  # separación del personaje con el borde de su celda
INICIO_X, INICIO_Y = MARGEN, MARGEN  # dentro de la primera celda

_LABERINTO_CACHE = {"clave": None, "paredes": None, "fondo": None}
_SPRITE_CACHE = {}

def leer_imagen(ruta):
    # cv2.imread falla en silencio (devuelve None) con rutas mal armadas o con tildes/espacios
    # en algunos sistemas; leer los bytes y decodificarlos funciona igual en Windows, Linux y macOS
    try:
        datos = np.fromfile(str(ruta), dtype=np.uint8)
    except OSError:
        return None
    if datos.size == 0:
        return None
    return cv2.imdecode(datos, cv2.IMREAD_COLOR)

def ruta_imagen(personaje):
    # El ImageField guarda "static/archivo.png": se resuelve contra la carpeta del proyecto
    return BASE_DIR / Path(personaje.imagen.name)

def url_imagen(personaje):
    # ?v=<fecha de modificación>: si se cambia la imagen, el navegador no usa la copia vieja de su caché
    try:
        v = int(ruta_imagen(personaje).stat().st_mtime)
    except OSError:
        return personaje.imagen.url
    return f"{personaje.imagen.url}?v={v}"

def _cargar_sprite(ruta):
    if ruta not in _SPRITE_CACHE:
        img = leer_imagen(ruta)
        if img is None:
            # Imagen faltante: un cuadrado morado en vez de romper el laberinto con un error 500
            img = np.full((TAM_PERSONAJE, TAM_PERSONAJE, 3), (255, 125, 199), dtype=np.uint8)
        img = recortar_cuadrado(img)
        _SPRITE_CACHE[ruta] = cv2.resize(img, (TAM_PERSONAJE, TAM_PERSONAJE), interpolation=cv2.INTER_NEAREST)
    return _SPRITE_CACHE[ruta]

def _obtener_base_laberinto(laberinto):
    primer_id = Pared.objects.values_list("id", flat=True).first()
    total = Pared.objects.count()
    clave = (primer_id, total)
    if _LABERINTO_CACHE["clave"] != clave:
        paredes = list(Pared.objects.all())
        fondo = np.full((H, W, 3), (22, 7, 12), dtype=np.uint8)
        for gx in range(0, W, CELDA_W):
            cv2.line(fondo, (gx, 0), (gx, H), (39, 13, 21), 1)
        for gy in range(0, H, CELDA_H):
            cv2.line(fondo, (0, gy), (W, gy), (39, 13, 21), 1)
        laberinto.dibujar(fondo, paredes)
        tx = (COLS - 1) * CELDA_W + MARGEN
        ty = (FILAS - 1) * CELDA_H + MARGEN
        Tesoro.dibujar_cofre(fondo, tx, ty, TAM_PERSONAJE)
        _LABERINTO_CACHE.update({"clave": clave, "paredes": paredes, "fondo": fondo})
    return _LABERINTO_CACHE["fondo"].copy(), _LABERINTO_CACHE["paredes"]
# Create your views here.
def dibujar_linea_horizontal(img, x_inicio, y, largo, grosor=5, color=(100, 200, 100)):                                                                                  
        for x in range(x_inicio, x_inicio + largo):                                                                                                                          
            #Punto inicial: (x, y)
            # Punto final: (x, y + grosor)  <- pequeña línea vertical
            cv2.line(img, (x, y), (x, y + grosor), color, 1)

def recortar_cuadrado(img):
    # Recorta el centro de la imagen para que sea cuadrada y no se deforme al escalar
    alto, ancho = img.shape[:2]
    lado = min(alto, ancho)
    y0 = (alto - lado) // 2
    x0 = (ancho - lado) // 2
    return img[y0:y0 + lado, x0:x0 + lado]

def nuevo_laberinto(ps):
    Laberinto().reiniciar()
    # El laberinto cambió: todos los personajes vuelven al inicio
    Personaje.objects.update(x=INICIO_X, y=INICIO_Y)
    ps.laberinto_completado = False
    ps.save()

def seleccion_personaje(request):
    # Al salir del tablero con el laberinto completado, se crea uno nuevo
    ps = PersonajeSeleccionado.objects.first()
    if ps and ps.laberinto_completado:
        nuevo_laberinto(ps)

    # Los personajes no van en el contexto: el template los pide con fetch a /api/personajes
    return render(request, "seleccion_personaje.html")

@require_GET
def listar_personajes(request):
    ps = PersonajeSeleccionado.objects.first()
    personajes = [
        {"id": p.id, "nombre": p.nombre, "imagen_url": url_imagen(p)}
        for p in Personaje.objects.order_by("id")
    ]
    return JsonResponse({
        "personajes": personajes,
        # La pantalla parte mostrando al personaje elegido actualmente
        "seleccionado_id": ps.seleccionado_id if ps else None,
    })

@require_POST
def seleccionar_personaje(request, id):
    personaje = get_object_or_404(Personaje, id=id)
    ps = PersonajeSeleccionado.objects.first()

    # Laberinto nuevo solo si no hay uno o si el anterior se completó
    hay_que_crear = ps is None or ps.laberinto_completado or Pared.objects.count() == 0

    if ps:
        ps.seleccionado = personaje
    else:
        ps = PersonajeSeleccionado(seleccionado=personaje)
    ps.save()

    if hay_que_crear:
        nuevo_laberinto(ps)

    return JsonResponse({"id": personaje.id, "nombre": personaje.nombre, "nuevo_laberinto": hay_que_crear})

def inicio(request):
    return render(request, "inicio.html")

def generar_imagen(request):
        ps = PersonajeSeleccionado.objects.first()
        if ps is None:
            return HttpResponse("Primero elige un personaje", status=409)
        p = ps.seleccionado
        jugador = Jugador(p)
        laberinto = Laberinto()
        key = request.GET.get("tecla", "")

        personaje = _cargar_sprite(ruta_imagen(p))
        x, y = p.x, p.y

        tx = (COLS - 1) * CELDA_W + MARGEN
        ty = (FILAS - 1) * CELDA_H + MARGEN

        # 1. Copiar base cacheada del laberinto (con grilla y tesoro)
        img, paredes = _obtener_base_laberinto(laberinto)
        Tesoro.brillo(img, tx, ty, TAM_PERSONAJE, time.time())   # el cofre late con luz propia

        # 2. Intento de movimiento
        ancho_p = personaje.shape[1]
        alto_p = personaje.shape[0]
        x_nuevo, y_nuevo = jugador.movimiento_personaje(key, ancho_p, alto_p, W, H)

        # 3. Colisión con las paredes del laberinto usando min/max (queda al ras de la pared)
        x_nuevo, y_nuevo = laberinto.resolver_colision(x, y, x_nuevo, y_nuevo, ancho_p, alto_p, key, jugador.velocidad, paredes)

        # 4. Guardar posición solo si cambió
        if x_nuevo != x or y_nuevo != y:
            x, y = x_nuevo, y_nuevo
            p.x = x
            p.y = y
            p.save(update_fields=["x", "y"])

        # 5. ¿Llegó al tesoro? -> laberinto completado
        if jugador.hay_colision(x, y, ancho_p, alto_p, tx, ty, TAM_PERSONAJE, TAM_PERSONAJE):
            if not ps.laberinto_completado:
                ps.laberinto_completado = True
                ps.save(update_fields=["laberinto_completado"])

        # 6. Dibujar al personaje en su posición final
        img[y:y+alto_p, x:x+ancho_p] = personaje

        if ps.laberinto_completado:
            cv2.rectangle(img, (W // 2 - 280, H // 2 - 42), (W // 2 + 280, H // 2 + 30), (22, 7, 12), -1)
            cv2.rectangle(img, (W // 2 - 280, H // 2 - 42), (W // 2 + 280, H // 2 + 30), (216, 123, 157), 2)
            cv2.putText(img, "LABERINTO COMPLETADO", (W // 2 - 245, H // 2 + 8), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 217, 232), 2)

        # 7. Responder imagen con estado de progreso
        ok, buffer = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 82])
        resp = HttpResponse(buffer.tobytes(), content_type="image/jpg")
        resp["X-Laberinto-Completado"] = "1" if ps.laberinto_completado else "0"
        resp["X-Capitulo-Actual"] = str(ps.capitulo_actual)
        return resp

def tablero(request):
    ps = PersonajeSeleccionado.objects.first()
    p = ps.seleccionado if ps else None
    personaje_seleccionado = {"id": p.id, "nombre": p.nombre, "imagen_url": url_imagen(p)} if p else None
    return render(request, "tablero.html", {
        "personaje_seleccionado": personaje_seleccionado,
        "laberinto_completado": ps.laberinto_completado if ps else False,
        "capitulo_actual": ps.capitulo_actual if ps else 1,
    })

def profe_revisando(request):
    f_personaje = Personaje.objects.filter(nombre="F").first()
    return render(request, "profe_revisando.html", {
        "f_id": f_personaje.id if f_personaje else None,
    })

def _capitulo_disponible(ps, num):
    # Se puede ver un capítulo ya jugado, o el actual si ya se terminó su laberinto
    if ps is None:
        return False
    return num < ps.capitulo_actual or (num == ps.capitulo_actual and ps.laberinto_completado)

def capitulo_ver(request, num):
    if not _capitulo_disponible(PersonajeSeleccionado.objects.first(), num):
        return redirect("tablero")
    # Si existe capitulo_N.html se muestra; si no, la pantalla de "próximamente"
    plantilla = f"capitulo_{num}.html"
    try:
        get_template(plantilla)
    except TemplateDoesNotExist:
        plantilla = "capitulo_proximamente.html"
    return render(request, plantilla, {"capitulo_num": num})

def completar_capitulo(request, num):
    ps = PersonajeSeleccionado.objects.first()
    # Solo avanza si se está terminando el capítulo actual (no se puede saltar escribiendo la URL)
    if ps and num == ps.capitulo_actual and ps.laberinto_completado:
        ps.capitulo_actual = num + 1
        nuevo_laberinto(ps)
    return redirect("tablero")

@require_POST
def reiniciar_partida(request):
    ps = PersonajeSeleccionado.objects.first()
    if ps:
        ps.capitulo_actual = 1
        nuevo_laberinto(ps)
    return JsonResponse({"ok": True, "capitulo_actual": 1})