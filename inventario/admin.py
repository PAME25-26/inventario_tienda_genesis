from django.contrib import admin
from django.contrib.admin import SimpleListFilter
from django.db.models import F
from .models import Categoria, Producto, MovimientoInventario


# =========================
# PERSONALIZACIÓN DEL ADMIN
# =========================
admin.site.site_header = "Control de Inventario – Tienda Génesis"
admin.site.site_title = "Inventario Tienda Génesis"
admin.site.index_title = "Panel de Administración"


# =========================
# FILTRO PERSONALIZADO: STOCK BAJO
# =========================
class StockBajoFilter(SimpleListFilter):
    title = "Stock bajo"
    parameter_name = "stock_bajo"

    def lookups(self, request, model_admin):
        return (
            ("si", "Sí"),
            ("no", "No"),
        )

    def queryset(self, request, queryset):
        if self.value() == "si":
            return queryset.filter(cantidad__lte=F("stock_minimo"))
        if self.value() == "no":
            return queryset.filter(cantidad__gt=F("stock_minimo"))
        return queryset


# =========================
# ADMIN DE CATEGORÍAS
# =========================
@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "nombre",
        "fecha_creacion",
    )

    search_fields = (
        "nombre",
    )

    ordering = (
        "nombre",
    )

    list_per_page = 10


# =========================
# ADMIN DE PRODUCTOS
# =========================
@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "nombre",
        "categoria",
        "precio",
        "cantidad",
        "stock_minimo",
        "stock_bajo",     # ✔ / ❌ automático
        "estado",
        "fecha_registro",
    )

    list_filter = (
        "categoria",
        "estado",
        StockBajoFilter,
    )

    search_fields = (
        "nombre",
        "categoria__nombre",   # 🔑 ajuste por ForeignKey
    )

    list_editable = (
        "precio",
        "cantidad",
        "stock_minimo",
        "estado",
    )

    ordering = (
        "-fecha_registro",
    )

    list_per_page = 10


# =========================
# ADMIN DE MOVIMIENTOS
# (ENTRADAS Y SALIDAS)
# =========================
@admin.register(MovimientoInventario)
class MovimientoInventarioAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "fecha",
        "producto",
        "tipo",
        "cantidad",
        "usuario",
        "motivo",
    )

    list_filter = (
        "tipo",
        "fecha",
        "producto",
    )

    search_fields = (
        "producto__nombre",
        "motivo",
    )

    readonly_fields = (
        "fecha",
    )

    ordering = (
        "-fecha",
    )

    list_per_page = 15
