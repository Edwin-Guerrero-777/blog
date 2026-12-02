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

    def test_vista_crear_publicacion(self):
        self.client.force_login(self.autor)
        respuesta = self.client.post(
            reverse("publicacion_nueva"),
            {
                "titulo": "Titulo nuevo",
                "contenido": "Contenido nuevo",
            },
        )
        self.assertEqual(respuesta.status_code, 302)
        nueva = Publicacion.objects.get(titulo="Titulo nuevo")
        self.assertRedirects(respuesta, nueva.get_absolute_url())
        self.assertEqual(nueva.contenido, "Contenido nuevo")
        self.assertEqual(nueva.autor, self.autor)

    def test_vista_crear_publicacion_sin_titulo(self):
        self.client.force_login(self.autor)
        respuesta = self.client.post(
            reverse("publicacion_nueva"),
            {"titulo": "", "contenido": "Contenido nuevo"},
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Este campo es obligatorio.")
        self.assertEqual(Publicacion.objects.count(), 1)

    def test_vista_editar_publicacion(self):
        self.client.force_login(self.autor)
        respuesta = self.client.post(
            reverse("publicacion_editar", kwargs={"pk": self.publicacion.pk}),
            {"titulo": "Titulo actualizado", "contenido": "Contenido actualizado"},
        )
        self.assertRedirects(respuesta, self.publicacion.get_absolute_url())
        self.publicacion.refresh_from_db()
        self.assertEqual(self.publicacion.titulo, "Titulo actualizado")
        self.assertEqual(self.publicacion.contenido, "Contenido actualizado")

    def test_vista_eliminar_publicacion(self):
        self.client.force_login(self.autor)
        respuesta = self.client.post(
            reverse("publicacion_eliminar", kwargs={"pk": self.publicacion.pk})
        )
        self.assertRedirects(respuesta, reverse("inicio"))
        self.assertFalse(Publicacion.objects.filter(pk=self.publicacion.pk).exists())

    def test_get_eliminar_no_borra_la_publicacion(self):
        self.client.force_login(self.autor)
        respuesta = self.client.get(
            reverse("publicacion_eliminar", kwargs={"pk": self.publicacion.pk})
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertTemplateUsed(respuesta, "publicacion_eliminar.html")
        self.assertContains(respuesta, "Titulo de prueba")
        self.assertTrue(Publicacion.objects.filter(pk=self.publicacion.pk).exists())

    def test_enlace_editar_en_inicio(self):
        self.client.force_login(self.autor)
        respuesta = self.client.get(reverse("inicio"))
        url = reverse("publicacion_editar", kwargs={"pk": self.publicacion.pk})
        self.assertContains(respuesta, f'href="{url}"')

    def test_formulario_nuevo_muestra_texto_de_ayuda(self):
        self.client.force_login(self.autor)
        respuesta = self.client.get(reverse("publicacion_nueva"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Máximo 200 caracteres.")

    def test_crear_requiere_sesion(self):
        url = reverse("publicacion_nueva")
        destino = f"{reverse('login')}?next={url}"
        self.assertRedirects(self.client.get(url), destino)
        respuesta = self.client.post(url, {"titulo": "X", "contenido": "Y"})
        self.assertRedirects(respuesta, destino)
        self.assertEqual(Publicacion.objects.count(), 1)

    def test_editar_requiere_sesion(self):
        url = reverse("publicacion_editar", kwargs={"pk": self.publicacion.pk})
        destino = f"{reverse('login')}?next={url}"
        self.assertRedirects(self.client.get(url), destino)
        respuesta = self.client.post(url, {"titulo": "Cambio", "contenido": "Cambio"})
        self.assertRedirects(respuesta, destino)
        self.publicacion.refresh_from_db()
        self.assertEqual(self.publicacion.titulo, "Titulo de prueba")

    def test_eliminar_sin_sesion_redirige_y_no_borra(self):
        url = reverse("publicacion_eliminar", kwargs={"pk": self.publicacion.pk})
        destino = f"{reverse('login')}?next={url}"
        self.assertRedirects(self.client.get(url), destino)
        self.assertRedirects(self.client.post(url), destino)
        self.assertTrue(Publicacion.objects.filter(pk=self.publicacion.pk).exists())

    def test_autor_se_asigna_desde_la_sesion(self):
        otro = get_user_model().objects.create_user(
            username="otro_usuario", password="clave-de-prueba-456"
        )
        self.client.force_login(otro)
        self.client.post(
            reverse("publicacion_nueva"),
            {"titulo": "Mia", "autor": self.autor.id, "contenido": "Texto"},
        )
        self.assertEqual(Publicacion.objects.get(titulo="Mia").autor, otro)

    def test_inicio_invita_a_registrarse_sin_sesion(self):
        respuesta = self.client.get(reverse("inicio"))
        self.assertContains(respuesta, "crea tu cuenta")
        self.assertContains(respuesta, f'href="{reverse("registro")}"')
        self.assertNotContains(respuesta, "Escribe una publicación")

    def test_inicio_con_sesion_muestra_enlace_para_escribir(self):
        self.client.force_login(self.autor)
        respuesta = self.client.get(reverse("inicio"))
        self.assertContains(respuesta, "Escribe una publicación")
        self.assertNotContains(respuesta, "crea tu cuenta")

    def test_botones_solo_para_el_autor(self):
        editar = reverse("publicacion_editar", kwargs={"pk": self.publicacion.pk})
        eliminar = reverse("publicacion_eliminar", kwargs={"pk": self.publicacion.pk})
        detalle = self.publicacion.get_absolute_url()

        self.client.force_login(self.autor)
        respuesta = self.client.get(detalle)
        self.assertContains(respuesta, f'href="{editar}"')
        self.assertContains(respuesta, f'href="{eliminar}"')

        otro = get_user_model().objects.create_user(
            username="otro_usuario", password="clave-de-prueba-456"
        )
        self.client.force_login(otro)
        for url in (detalle, reverse("inicio")):
            respuesta = self.client.get(url)
            self.assertNotContains(respuesta, f'href="{editar}"')
            self.assertNotContains(respuesta, f'href="{eliminar}"')

        self.client.logout()
        for url in (detalle, reverse("inicio")):
            respuesta = self.client.get(url)
            self.assertNotContains(respuesta, f'href="{editar}"')
            self.assertNotContains(respuesta, f'href="{eliminar}"')
