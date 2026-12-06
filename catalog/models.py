from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=80)
    # A category with a parent is a sub-category, e.g. Food -> Burgers.
    # PROTECT: a category that still has sub-categories cannot be deleted by mistake.
    parent = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="children",
    )

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "categories"

    def __str__(self):
        # Shows "Food › Burgers" in dropdowns, so sub-categories are easy to tell apart
        if self.parent:
            return f"{self.parent.name} › {self.name}"
        return self.name


class Item(models.Model):
    # PROTECT: a category that still has dishes cannot be deleted, so no dish is lost
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="items")
    name = models.CharField(max_length=100)
    # Search looks in the name AND the description (ingredients), as the brief asks
    description = models.TextField(help_text="Ingredients and a short description.")
    # DecimalField, not FloatField: money must not have rounding errors
    price = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    # ImageField needs Pillow; files are saved in media/items/
    image = models.ImageField(upload_to="items/")
    is_vegan = models.BooleanField(default=False)
    is_spicy = models.BooleanField(default=False)
    # Waiters untick this when a dish is sold out
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name