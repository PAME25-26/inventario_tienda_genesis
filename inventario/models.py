from django.db import models
from django.contrib.auth.models import User


# =========================
# CATEGORÍA
# =========================
class Categoria(models.Model):
    nombre = models.CharField(
        max_length=50,
        unique=True,
        verbose_name="Nombre de la categoría"
    )

    fecha_creacion = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Fecha de creación"
    )

    class Meta:
        verbose_name = "Categoría"
        verbose_name_plural = "Categorías"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


# =========================
# PRODUCTO
# =========================
class Producto(models.Model):
    nombre = models.CharField(
        max_length=100,
        verbose_name="Nombre del producto"
    )

    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT,
        related_name="productos",
        verbose_name="Categoría"
    )

    precio = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        verbose_name="Precio"
    )

    cantidad = models.PositiveIntegerField(
        verbose_name="Cantidad en stock"
    )

    stock_minimo = models.PositiveIntegerField(
        default=5,
        verbose_name="Stock mínimo"
    )

    estado = models.BooleanField(
        default=True,
        verbose_name="Activo"
    )

    fecha_registro = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Fecha de registro"
    )

    # =========================
    # INDICADOR DE STOCK
    # =========================
    def stock_bajo(self):
        """
        Retorna True si el stock es menor o igual al stock mínimo
        """
        return self.cantidad <= self.stock_minimo

    stock_bajo.boolean = True
    stock_bajo.short_description = "Stock bajo"

    def __str__(self):
        return self.nombre


# =========================
# MOVIMIENTOS DE INVENTARIO
# (ENTRADAS Y SALIDAS)
# =========================
class MovimientoInventario(models.Model):

    TIPO_ENTRADA = "ENTRADA"
    TIPO_SALIDA = "SALIDA"

    TIPO_CHOICES = (
        (TIPO_ENTRADA, "Entrada"),
        (TIPO_SALIDA, "Salida"),
    )

    producto = models.ForeignKey(
        Producto,
        on_delete=models.CASCADE,
        related_name="movimientos",
        verbose_name="Producto"
    )

    tipo = models.CharField(
        max_length=10,
        choices=TIPO_CHOICES,
        verbose_name="Tipo de movimiento"
    )

    cantidad = models.PositiveIntegerField(
        verbose_name="Cantidad"
    )

    motivo = models.CharField(
        max_length=150,
        blank=True,
        verbose_name="Motivo / Observación"
    )

    fecha = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Fecha del movimiento"
    )

    usuario = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Usuario responsable"
    )

    class Meta:
        verbose_name = "Movimiento de inventario"
        verbose_name_plural = "Movimientos de inventario"
        ordering = ["-fecha"]

    def save(self, *args, **kwargs):
        """
        Al guardar el movimiento:
        - ENTRADA → suma stock
        - SALIDA → resta stock
        """
        if not self.pk:  # Solo cuando es nuevo
            if self.tipo == self.TIPO_ENTRADA:
                self.producto.cantidad += self.cantidad

            elif self.tipo == self.TIPO_SALIDA:
                if self.producto.cantidad < self.cantidad:
                    raise ValueError("Stock insuficiente para realizar la salida")
                self.producto.cantidad -= self.cantidad

            self.producto.save()

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.tipo} - {self.producto.nombre} ({self.cantidad})"
