from django.urls import path

from .views import VistaDetallePublicacion, VistaInicio

urlpatterns = [
    path("", VistaInicio.as_view(), name="inicio"),
    path(
        "publicacion/<int:pk>/",
        VistaDetallePublicacion.as_view(),
        name="publicacion_detalle",
    ),
]
