from rest_framework.routers import DefaultRouter
from .views import LibroViewSet, PrestamoViewSet, UsuarioViewSet

router = DefaultRouter()
router.register('libros', LibroViewSet, basename='libro')
router.register('prestamos', PrestamoViewSet, basename='prestamo')
router.register('usuarios', UsuarioViewSet, basename='usuario')
urlpatterns = router.urls
