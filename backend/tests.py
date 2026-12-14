from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from backend.models import Personaje, PersonajeSeleccionado


class SeleccionPersonajeTests(TestCase):
    def setUp(self):
        self.personajes = [
            Personaje.objects.create(nombre=n, imagen="static/f_pixel.png") for n in ("A", "B", "C")
        ]

    def test_nombre_no_se_repite(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Personaje.objects.create(nombre="A", imagen="static/f_pixel.png")

    def test_get_entrega_todos(self):
        datos = self.client.get(reverse("listar_personajes")).json()
        self.assertEqual([p["nombre"] for p in datos["personajes"]], ["A", "B", "C"])
        self.assertIsNone(datos["seleccionado_id"])

    def test_post_selecciona(self):
        elegido = self.personajes[2]
        res = self.client.post(reverse("seleccionar_personaje", args=[elegido.id]))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(PersonajeSeleccionado.objects.get().seleccionado, elegido)
        datos = self.client.get(reverse("listar_personajes")).json()
        self.assertEqual(datos["seleccionado_id"], elegido.id)

    def test_metodos_y_personaje_inexistente(self):
        self.assertEqual(self.client.post(reverse("listar_personajes")).status_code, 405)
        self.assertEqual(self.client.get(reverse("seleccionar_personaje", args=[1])).status_code, 405)
        self.assertEqual(self.client.post(reverse("seleccionar_personaje", args=[99999])).status_code, 404)
