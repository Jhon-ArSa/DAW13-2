from django.test import TestCase

# Create your tests here.
from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework.test import APIClient
from .models import Categoria, Producto


class EcommerceApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.vendedor = User.objects.create_user('vendedor_test', password='Test123!')
        self.categoria = Categoria.objects.create(nombre='laptops', descripcion='Portatiles')
        self.producto = Producto.objects.create(sku='TEST-1', nombre='Laptop Gamer', descripcion='Prueba',
                                                marca='Dell', categoria=self.categoria,
                                                vendedor=self.vendedor, precio='1500.00', stock=10)

    def test_catalogo_publico(self):
        response = self.client.get('/api/productos/')
        self.assertEqual(response.status_code, 200)

    def test_filtro_marca(self):
        response = self.client.get('/api/productos/?marca=dell')
        self.assertEqual(response.status_code, 200)
