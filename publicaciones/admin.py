from django.contrib import admin

from .models import Publicacion


@admin.register(Publicacion)
class PublicacionAdmin(admin.ModelAdmin):
    list_display = ("titulo", "autor", "fecha")
    list_filter = ("fecha", "autor")
    search_fields = ("titulo", "contenido")
