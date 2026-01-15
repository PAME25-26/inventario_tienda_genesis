from django.contrib import admin
from django.urls import path, include
from inventario import views

urlpatterns = [
    # LOGIN como pantalla principal
    path('', views.login_view, name='login'),

    # RUTAS DEL INVENTARIO (CRUD)
    path('inventario/', include('inventario.urls')),

    # ADMIN DJANGO
    path('admin/', admin.site.urls),
]
