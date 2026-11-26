# Practica Semana 13 - APIs REST con Django REST Framework

Proyecto desarrollado con Django 5.2.19 y Django REST Framework 3.16.1. Incluye dos APIs:

- Biblioteca universitaria en `/api/libros/`, `/api/prestamos/` y `/api/usuarios/`
- E-commerce TecnoMarket en `/api/productos/`, `/api/carrito/`, `/api/ordenes/` y `/api/resenas/`

## Instalacion

```powershell
cd "D:\desarrollo de aplicaciones web\semana 13 -2"
py -m venv venv
venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python populate_data.py
python manage.py runserver
```

## Documentacion

- Panel gráfico: `http://127.0.0.1:8000/`

- Swagger UI: `http://127.0.0.1:8000/api/docs/`
- ReDoc: `http://127.0.0.1:8000/api/redoc/`
- Esquema OpenAPI: `http://127.0.0.1:8000/api/schema/`

## Autenticacion

- Token DRF: `POST /api/token/` con `username` y `password`
- JWT: `POST /api/jwt/token/` y `POST /api/jwt/refresh/`

La poblacion crea el administrador `admin` con clave `Admin123!` y usuarios `user1` a `user20` con clave `Usuario123!`.

## Endpoints principales

| Recurso | Metodos |
|---|---|
| `/api/libros/` | GET, POST, PUT, PATCH, DELETE |
| `/api/prestamos/` | GET, POST |
| `/api/prestamos/{id}/devolver/` | POST |
| `/api/prestamos/vencidos/` | GET |
| `/api/usuarios/` | GET |
| `/api/usuarios/perfil/` | GET |
| `/api/productos/` | GET, POST, PUT, PATCH, DELETE |
| `/api/productos/{id}/resenas/` | GET |
| `/api/resenas/` | GET, POST, DELETE |
| `/api/carrito/` | GET |
| `/api/carrito/agregar/` | POST |
| `/api/carrito/eliminar/` | POST |
| `/api/carrito/actualizar/` | POST |
| `/api/carrito/vaciar/` | POST |
| `/api/carrito/checkout/` | POST |
| `/api/ordenes/` | GET, POST, PATCH |
| `/api/ordenes/mis-ordenes/` | GET |
| `/api/ordenes/{id}/cancelar/` | POST |

Ejemplos de filtros:

- `/api/libros/?categoria=ingenieria&anio__gte=2020&ordering=-anio&search=sistemas`
- `/api/productos/?categoria__nombre=laptops&marca=dell&precio_min=500&precio_max=2000&ordering=-precio`

## Arquitectura

```text
config/
  settings.py
  urls.py
biblioteca/
  models.py
  serializers.py
  views.py
  urls.py
ecommerce/
  models.py
  serializers.py
  views.py
  urls.py
```
