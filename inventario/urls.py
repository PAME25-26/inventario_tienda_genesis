from django.urls import path
from . import views

urlpatterns = [

    # =====================
    # LOGIN / LOGOUT
    # =====================
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),

    # =====================
    # DASHBOARD
    # =====================
    path("", views.dashboard, name="dashboard"),

    # =====================
    # PRODUCTOS (CRUD)
    # =====================
    path("productos/", views.lista_productos, name="lista_productos"),
    path("productos/crear/", views.crear_producto, name="crear_producto"),
    path("productos/editar/<int:id>/", views.editar_producto, name="editar_producto"),
    path("productos/eliminar/<int:id>/", views.eliminar_producto, name="eliminar_producto"),

    # =====================
    # INVENTARIO
    # =====================
    path("entrada/", views.entrada_producto, name="entrada_producto"),
    path("salida/", views.salida_producto, name="salida_producto"),

    # 🔹 MOVIMIENTO (ENTRADA / SALIDA UNIFICADO)
    path("movimiento/", views.movimiento, name="movimiento"),

    # KARDEX
    path("kardex/", views.kardex, name="kardex"),

    # =====================
    # REPORTES
    # =====================
    path("reportes/", views.reportes, name="reportes"),
    path("reportes/pdf/", views.reportes_pdf, name="reportes_pdf"),
]
