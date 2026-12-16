"""
Pruebas de autenticación, permisos y documentación.

Ejecutar con:  python manage.py test api_ventas
"""
from django.contrib.auth.models import Group, User
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .models import Categoria, Producto


class SeguridadBaseTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('crear_grupos', verbosity=0)
        cls.categoria = Categoria.objects.create(nombre='Bebidas')
        cls.producto = Producto.objects.create(nombre='Jugo', descripcion='1L', precio=1990, categoria=cls.categoria)
        cls.usuarios = {}
        for nombre, grupo in (('admin_t', 'Administradores'), ('vendedor', 'Vendedores'),
                              ('consultor', 'Consultores'), ('sin_grupo', None)):
            u = User.objects.create_user(nombre, password='ClaveSegura.2026')
            if grupo:
                u.groups.add(Group.objects.get(name=grupo))
            cls.usuarios[nombre] = u

    def entrar(self, nombre):
        self.client.force_login(self.usuarios[nombre])


class LoginLogoutTest(SeguridadBaseTest):
    def test_login_exitoso_crea_sesion(self):
        r = self.client.post(reverse('login'), {'username': 'vendedor', 'password': 'ClaveSegura.2026'})
        self.assertRedirects(r, reverse('bienvenida'))
        self.assertIn('_auth_user_id', self.client.session)

    def test_login_fallido(self):
        r = self.client.post(reverse('login'), {'username': 'vendedor', 'password': 'mala'})
        self.assertEqual(r.status_code, 200)
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_logout_elimina_sesion(self):
        self.entrar('vendedor')
        r = self.client.post(reverse('logout'))
        self.assertRedirects(r, reverse('bienvenida'))
        self.assertNotIn('_auth_user_id', self.client.session)


class PermisosWebTest(SeguridadBaseTest):
    def test_anonimo_redirige_a_login(self):
        r = self.client.get(reverse('producto_list'))
        self.assertRedirects(r, f"{reverse('login')}?next={reverse('producto_list')}")

    def test_sin_grupo_recibe_403(self):
        self.entrar('sin_grupo')
        self.assertEqual(self.client.get(reverse('producto_list')).status_code, 403)

    def test_consultor_solo_lee(self):
        self.entrar('consultor')
        self.assertEqual(self.client.get(reverse('producto_list')).status_code, 200)
        self.assertEqual(self.client.get(reverse('producto_create')).status_code, 403)
        self.assertEqual(self.client.get(reverse('producto_update', args=[self.producto.pk])).status_code, 403)
        self.assertEqual(self.client.get(reverse('producto_delete', args=[self.producto.pk])).status_code, 403)

    def test_vendedor_crea_y_edita_pero_no_elimina(self):
        self.entrar('vendedor')
        self.assertEqual(self.client.get(reverse('producto_create')).status_code, 200)
        self.assertEqual(self.client.get(reverse('producto_update', args=[self.producto.pk])).status_code, 200)
        self.assertEqual(self.client.post(reverse('producto_delete', args=[self.producto.pk])).status_code, 403)
        self.assertTrue(Producto.objects.filter(pk=self.producto.pk).exists())

    def test_administrador_elimina(self):
        self.entrar('admin_t')
        r = self.client.post(reverse('producto_delete', args=[self.producto.pk]))
        self.assertRedirects(r, reverse('producto_list'))
        self.assertFalse(Producto.objects.filter(pk=self.producto.pk).exists())


class PermisosApiTest(SeguridadBaseTest):
    def test_api_anonimo_rechazado(self):
        self.assertEqual(self.client.get('/api/productos/').status_code, 403)

    def test_api_sin_permiso_view(self):
        self.entrar('sin_grupo')
        self.assertEqual(self.client.get('/api/productos/').status_code, 403)

    def test_api_consultor_lee_pero_no_crea(self):
        self.entrar('consultor')
        self.assertEqual(self.client.get('/api/productos/').status_code, 200)
        r = self.client.post('/api/categorias/', {'nombre': 'Snacks'})
        self.assertEqual(r.status_code, 403)

    def test_api_vendedor_crea(self):
        self.entrar('vendedor')
        r = self.client.post('/api/categorias/', {'nombre': 'Snacks'})
        self.assertEqual(r.status_code, 201)


class DocumentacionTest(TestCase):
    def test_swagger_y_redoc(self):
        self.assertEqual(self.client.get(reverse('schema-swagger-ui')).status_code, 200)
        self.assertEqual(self.client.get(reverse('schema-redoc')).status_code, 200)
        r = self.client.get('/swagger.json')
        self.assertEqual(r.status_code, 200)
        self.assertIn('/productos/', r.json()['paths'])