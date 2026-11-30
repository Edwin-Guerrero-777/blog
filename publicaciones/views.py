from django.views.generic import DetailView, ListView

from .models import Publicacion


class VistaInicio(ListView):
    queryset = Publicacion.objects.select_related("autor")
    template_name = "inicio.html"
    context_object_name = "publicaciones"


class VistaDetallePublicacion(DetailView):
    queryset = Publicacion.objects.select_related("autor")
    template_name = "publicacion_detalle.html"
    context_object_name = "publicacion"
