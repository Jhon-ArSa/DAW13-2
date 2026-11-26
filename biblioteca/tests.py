from django.test import TestCase

# Create your tests here.
from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework.test import APIClient
from .models import Autor, Libro


class BibliotecaApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = User.objects.create_superuser('admin_test', 'admin@test.local', 'Test123!')
        self.autor = Autor.objects.create(nombre='Ada Lovelace', nacionalidad='Britanica', biografia='Pionera')
        self.libro = Libro.objects.create(isbn='978-test', titulo='Algoritmos', autor=self.autor,
                                          editorial='UNCP', anio=2024, categoria='ingenieria',
                                          stock=3, estante='A1', piso='1')

    def test_catalogo_publico(self):
        response = self.client.get('/api/libros/')
        self.assertEqual(response.status_code, 200)
        self.assertIn('results', response.data)

    def test_filtro_categoria(self):
        response = self.client.get('/api/libros/?categoria=ingenieria')
        self.assertEqual(response.status_code, 200)

    def test_dashboard_grafico_biblioteca(self):
        response = self.client.get('/?seccion=biblioteca')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Panel de control de APIs')

    def test_dashboard_grafico_ecommerce(self):
        response = self.client.get('/?seccion=ecommerce')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Catálogo tecnológico')
