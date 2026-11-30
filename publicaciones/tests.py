from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Publicacion


class PublicacionTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.autor = get_user_model().objects.create_user(
            username="autor_prueba", password="clave-de-prueba-123"
        )
        cls.publicacion = Publicacion.objects.create(
            titulo="Titulo de prueba",
            autor=cls.autor,
            contenido="Contenido de prueba para la publicacion.",
        )

    def test_modelo_publicacion(self):
        self.assertEqual(str(self.publicacion), "Titulo de prueba")
        self.assertEqual(self.publicacion.autor, self.autor)
        self.assertEqual(
            self.publicacion.contenido, "Contenido de prueba para la publicacion."
        )
        self.assertIsNotNone(self.publicacion.fecha)

    def test_url_lista(self):
        self.assertEqual(reverse("inicio"), "/")

    def test_url_detalle(self):
        url = f"/publicacion/{self.publicacion.pk}/"
        self.assertEqual(self.publicacion.get_absolute_url(), url)
        self.assertEqual(
            reverse("publicacion_detalle", kwargs={"pk": self.publicacion.pk}), url
        )

    def test_vista_lista(self):
        respuesta = self.client.get(reverse("inicio"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertTemplateUsed(respuesta, "inicio.html")
        self.assertContains(respuesta, "Titulo de prueba")
        self.assertContains(respuesta, self.publicacion.get_absolute_url())
        self.assertEqual(len(respuesta.context["publicaciones"]), 1)

    def test_vista_detalle(self):
        respuesta = self.client.get(self.publicacion.get_absolute_url())
        self.assertEqual(respuesta.status_code, 200)
        self.assertTemplateUsed(respuesta, "publicacion_detalle.html")
        self.assertContains(respuesta, "Contenido de prueba para la publicacion.")
        self.assertEqual(respuesta.context["publicacion"], self.publicacion)

        inexistente = self.client.get(
            reverse("publicacion_detalle", kwargs={"pk": 99999})
        )
        self.assertEqual(inexistente.status_code, 404)

    def test_enlace_volver_al_inicio(self):
        respuesta = self.client.get(self.publicacion.get_absolute_url())
        self.assertContains(
            respuesta,
            f'<a class="volver" href="{reverse("inicio")}">Volver al inicio</a>',
            html=True,
        )
        destino = self.client.get(reverse("inicio"))
        self.assertEqual(destino.status_code, 200)
        self.assertTemplateUsed(destino, "inicio.html")

    def test_pie_de_pagina_y_favicon(self):
        respuesta = self.client.get(reverse("inicio"))
        self.assertContains(respuesta, "Edwin Guerrero")
        self.assertContains(respuesta, 'rel="icon"')
