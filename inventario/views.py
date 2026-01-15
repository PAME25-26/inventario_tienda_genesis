from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import F, Count
from django.http import HttpResponse
from django.template.loader import get_template
from django.conf import settings
from datetime import datetime
from xhtml2pdf import pisa
import os

from .models import Producto, MovimientoInventario


# =====================
# LOGIN Y LOGOUT
# =====================
def login_view(request):
    mensaje = ""
    if request.method == "POST":
        usuario = request.POST.get("username")
        clave = request.POST.get("password")
        user = authenticate(request, username=usuario, password=clave)

        if user:
            login(request, user)
            return redirect("dashboard")
        else:
            mensaje = "Usuario o contraseña incorrectos"

    return render(request, "inventario/login.html", {"mensaje": mensaje})


def logout_view(request):
    logout(request)
    return redirect("login")


# =====================
# DASHBOARD
# =====================
@login_required
def dashboard(request):
    context = {
        "total_productos": Producto.objects.count(),
        "productos_activos": Producto.objects.filter(estado=True).count(),
        "productos_stock_bajo": Producto.objects.filter(
            cantidad__lte=F("stock_minimo")
        ).count(),
    }
    return render(request, "inventario/dashboard.html", context)


# =====================
# LISTA PRODUCTOS
# =====================
@login_required
def lista_productos(request):
    productos = Producto.objects.all()

    if request.GET.get("buscar"):
        productos = productos.filter(nombre__icontains=request.GET["buscar"])

    if request.GET.get("categoria"):
        productos = productos.filter(categoria=request.GET["categoria"])

    if request.GET.get("stock_bajo"):
        productos = productos.filter(cantidad__lte=F("stock_minimo"))

    categorias = Producto.objects.values_list("categoria", flat=True).distinct()

    return render(
        request,
        "inventario/lista_productos.html",
        {"productos": productos, "categorias": categorias}
    )


# =====================
# CREAR PRODUCTO
# =====================
@login_required
def crear_producto(request):
    if request.method == "POST":
        nombre = request.POST["nombre"].strip()
        categoria = request.POST["categoria"].strip()
        precio = float(request.POST["precio"])
        cantidad = int(request.POST["cantidad"])
        stock_minimo = int(request.POST["stock_minimo"])

        # 🔒 Validar precio
        if precio <= 0:
            messages.error(request, "⚠️ El precio debe ser mayor a 0")
            return redirect("crear_producto")

        # 🔒 Validar producto duplicado
        if Producto.objects.filter(
            nombre__iexact=nombre,
            categoria__iexact=categoria
        ).exists():
            messages.error(
                request,
                "⚠️ Ya existe un producto con ese nombre y categoría"
            )
            return redirect("crear_producto")

        Producto.objects.create(
            nombre=nombre,
            categoria=categoria,
            precio=precio,
            cantidad=cantidad,
            stock_minimo=stock_minimo,
            estado=True,
        )

        messages.success(request, "✅ Producto creado correctamente")
        return redirect("lista_productos")

    return render(request, "inventario/crear_producto.html")


# =====================
# EDITAR PRODUCTO
# =====================
@login_required
def editar_producto(request, id):
    producto = get_object_or_404(Producto, id=id)

    if request.method == "POST":
        precio = float(request.POST["precio"])

        if precio <= 0:
            messages.error(request, "⚠️ El precio debe ser mayor a 0")
            return redirect("editar_producto", id=id)

        producto.nombre = request.POST["nombre"]
        producto.categoria = request.POST["categoria"]
        producto.precio = precio
        producto.cantidad = request.POST["cantidad"]
        producto.stock_minimo = request.POST["stock_minimo"]
        producto.save()

        messages.info(request, "✅ Producto actualizado correctamente")
        return redirect("lista_productos")

    return render(
        request,
        "inventario/editar_producto.html",
        {"producto": producto}
    )


# =====================
# ELIMINAR PRODUCTO
# =====================
@login_required
def eliminar_producto(request, id):
    producto = get_object_or_404(Producto, id=id)

    if request.method == "POST":
        producto.delete()
        messages.warning(request, "🗑️ Producto eliminado correctamente")
        return redirect("lista_productos")

    return render(
        request,
        "inventario/eliminar_producto.html",
        {"producto": producto}
    )


# =====================
# ENTRADA INVENTARIO
# =====================
@login_required
def entrada_producto(request):
    productos = Producto.objects.filter(estado=True)

    if request.method == "POST":
        producto = get_object_or_404(Producto, id=request.POST["producto"])
        cantidad = int(request.POST["cantidad"])

        MovimientoInventario.objects.create(
            producto=producto,
            tipo=MovimientoInventario.TIPO_ENTRADA,
            cantidad=cantidad,
            motivo=request.POST.get("motivo", ""),
            usuario=request.user
        )

        messages.success(request, "📥 Entrada registrada correctamente")
        return redirect("kardex")

    return render(request, "inventario/entrada.html", {"productos": productos})


# =====================
# SALIDA INVENTARIO
# =====================
@login_required
def salida_producto(request):
    productos = Producto.objects.filter(estado=True)

    if request.method == "POST":
        producto = get_object_or_404(Producto, id=request.POST["producto"])
        cantidad = int(request.POST["cantidad"])

        if cantidad > producto.cantidad:
            messages.error(request, "⚠️ Stock insuficiente")
            return redirect("salida_producto")

        MovimientoInventario.objects.create(
            producto=producto,
            tipo=MovimientoInventario.TIPO_SALIDA,
            cantidad=cantidad,
            motivo=request.POST.get("motivo", ""),
            usuario=request.user
        )

        messages.success(request, "📤 Salida registrada correctamente")
        return redirect("kardex")

    return render(request, "inventario/salida.html", {"productos": productos})


# =====================
# MOVIMIENTO UNIFICADO
# =====================
@login_required
def movimiento(request):
    productos = Producto.objects.filter(estado=True)

    if request.method == "POST":
        producto_id = request.POST.get("producto")
        tipo = request.POST.get("tipo")
        cantidad = int(request.POST.get("cantidad", 0))
        motivo = request.POST.get("motivo", "")

        producto = get_object_or_404(Producto, id=producto_id)

        if cantidad <= 0:
            messages.error(request, "⚠️ La cantidad debe ser mayor a 0")
            return redirect("movimiento")

        if tipo == MovimientoInventario.TIPO_SALIDA and cantidad > producto.cantidad:
            messages.error(request, "⚠️ Stock insuficiente")
            return redirect("movimiento")

        MovimientoInventario.objects.create(
            producto=producto,
            tipo=tipo,
            cantidad=cantidad,
            motivo=motivo,
            usuario=request.user
        )

        messages.success(request, "🔄 Movimiento registrado correctamente")
        return redirect("kardex")

    return render(
        request,
        "inventario/movimiento.html",
        {"productos": productos}
    )


# =====================
# KARDEX
# =====================
@login_required
def kardex(request):
    movimientos = MovimientoInventario.objects.select_related(
        "producto", "usuario"
    )

    if request.GET.get("tipo"):
        movimientos = movimientos.filter(tipo=request.GET["tipo"])

    if request.GET.get("producto"):
        movimientos = movimientos.filter(producto_id=request.GET["producto"])

    productos = Producto.objects.all()

    return render(
        request,
        "inventario/kardex.html",
        {
            "movimientos": movimientos,
            "productos": productos,
        }
    )


# =====================
# REPORTES HTML
# =====================
@login_required
def reportes(request):
    context = {
        "total_productos": Producto.objects.count(),
        "productos_activos": Producto.objects.filter(estado=True).count(),
        "productos_inactivos": Producto.objects.filter(estado=False).count(),
        "productos_stock_bajo": Producto.objects.filter(
            cantidad__lte=F("stock_minimo")
        ),
        "total_stock_bajo": Producto.objects.filter(
            cantidad__lte=F("stock_minimo")
        ).count(),
        "productos_por_categoria": (
            Producto.objects.values("categoria")
            .annotate(total=Count("id"))
            .order_by("categoria")
        ),
    }

    return render(request, "inventario/reportes.html", context)


# =====================
# REPORTES PDF
# =====================
@login_required
def reportes_pdf(request):

    logo_path = os.path.join(
        settings.BASE_DIR,
        "inventario",
        "static",
        "inventario",
        "logo_tienda_genesis.png"
    )

    context = {
        "total_productos": Producto.objects.count(),
        "productos_activos": Producto.objects.filter(estado=True).count(),
        "productos_inactivos": Producto.objects.filter(estado=False).count(),
        "productos_stock_bajo": Producto.objects.filter(
            cantidad__lte=F("stock_minimo")
        ),
        "total_stock_bajo": Producto.objects.filter(
            cantidad__lte=F("stock_minimo")
        ).count(),
        "productos_por_categoria": (
            Producto.objects.values("categoria")
            .annotate(total=Count("id"))
            .order_by("categoria")
        ),
        "fecha_generacion": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "logo": logo_path,
    }

    template = get_template("inventario/reportes_pdf.html")
    html = template.render(context)

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = "inline; filename=reporte_inventario.pdf"

    pisa.CreatePDF(html, dest=response, encoding="UTF-8")
    return response
