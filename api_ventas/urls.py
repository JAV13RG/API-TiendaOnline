from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

# Iniciar el router (API REST - Evaluación 2)
router = DefaultRouter()

# Registrar las vistas en el router
router.register(r'categorias', views.CategoriaViewSet)
router.register(r'productos', views.ProductoViewSet)

urlpatterns = [
    # Vista pública
    path('', views.bienvenida, name='bienvenida'),  # Ruta raiz

    # CRUD web de Categorías
    path('categorias/', views.CategoriaListView.as_view(), name='categoria_list'),
    path('categorias/nueva/', views.CategoriaCreateView.as_view(), name='categoria_create'),
    path('categorias/<int:pk>/', views.CategoriaDetailView.as_view(), name='categoria_detail'),
    path('categorias/<int:pk>/editar/', views.CategoriaUpdateView.as_view(), name='categoria_update'),
    path('categorias/<int:pk>/eliminar/', views.CategoriaDeleteView.as_view(), name='categoria_delete'),

    # CRUD web de Productos
    path('productos/', views.ProductoListView.as_view(), name='producto_list'),
    path('productos/nuevo/', views.ProductoCreateView.as_view(), name='producto_create'),
    path('productos/<int:pk>/', views.ProductoDetailView.as_view(), name='producto_detail'),
    path('productos/<int:pk>/editar/', views.ProductoUpdateView.as_view(), name='producto_update'),
    path('productos/<int:pk>/eliminar/', views.ProductoDeleteView.as_view(), name='producto_delete'),

    # API REST
    path('api/', include(router.urls)),
]
