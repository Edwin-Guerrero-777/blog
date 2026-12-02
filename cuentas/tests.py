from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.test import TestCase
from django.urls import reverse

CLAVE = "Clave-segura-9271"


class RegistroTests(TestCase):
    def test_url_registro(self):
        self.assertEqual(reverse("registro"), "/cuentas/registro/")

    def test_pagina_registro(self):
        respuesta = self.client.get(reverse("registro"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertTemplateUsed(respuesta, "registration/registro.html")
        self.assertIsInstance(respuesta.context["form"], UserCreationForm)

    def test_registro_crea_usuario_e_inicia_sesion(self):
        respuesta = self.client.post(
            reverse("registro"),
            {"username": "ana", "password1": CLAVE, "password2": CLAVE},
        )
        self.assertRedirects(respuesta, reverse("inicio"))
        usuario = get_user_model().objects.get(username="ana")
        self.assertEqual(self.client.session["_auth_user_id"], str(usuario.pk))
        self.assertNotEqual(usuario.password, CLAVE)
        self.assertTrue(usuario.check_password(CLAVE))

    def test_registro_con_contrasenas_distintas(self):
        respuesta = self.client.post(
            reverse("registro"),
            {"username": "ana", "password1": CLAVE, "password2": "otra-clave-1234"},
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertIn("password2", respuesta.context["form"].errors)
        self.assertFalse(get_user_model().objects.filter(username="ana").exists())
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_registro_con_usuario_repetido(self):
        get_user_model().objects.create_user(username="ana", password=CLAVE)
        respuesta = self.client.post(
            reverse("registro"),
            {"username": "ana", "password1": CLAVE, "password2": CLAVE},
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertIn("username", respuesta.context["form"].errors)
        self.assertEqual(get_user_model().objects.count(), 1)


class SesionTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.usuario = get_user_model().objects.create_user(
            username="ana", password=CLAVE
        )

    def test_pagina_login(self):
        respuesta = self.client.get(reverse("login"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertTemplateUsed(respuesta, "registration/login.html")

    def test_login_redirige_al_inicio(self):
        respuesta = self.client.post(
            reverse("login"), {"username": "ana", "password": CLAVE}
        )
        self.assertRedirects(respuesta, reverse("inicio"))
        self.assertEqual(self.client.session["_auth_user_id"], str(self.usuario.pk))

    def test_login_con_contrasena_incorrecta(self):
        respuesta = self.client.post(
            reverse("login"), {"username": "ana", "password": "incorrecta"}
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_logout_por_post_cierra_la_sesion(self):
        self.client.force_login(self.usuario)
        respuesta = self.client.post(reverse("logout"))
        self.assertRedirects(respuesta, reverse("inicio"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_logout_por_get_no_esta_permitido(self):
        self.client.force_login(self.usuario)
        respuesta = self.client.get(reverse("logout"))
        self.assertEqual(respuesta.status_code, 405)
        self.assertIn("_auth_user_id", self.client.session)

    def test_barra_de_navegacion_segun_la_sesion(self):
        sin_sesion = self.client.get(reverse("inicio"))
        self.assertContains(sin_sesion, "Iniciar sesión")
        self.assertContains(sin_sesion, "Registrarse")
        self.assertNotContains(sin_sesion, "Cerrar sesión")

        self.client.force_login(self.usuario)
        con_sesion = self.client.get(reverse("inicio"))
        self.assertContains(con_sesion, "Hola, ana")
        self.assertContains(con_sesion, "Cerrar sesión")
        self.assertNotContains(con_sesion, "Registrarse")
