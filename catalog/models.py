from decimal import Decimal

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

# The 5 menu designs from the static site. The first value matches the CSS class
# in menu-theme.css (theme-elegant-dark, ...), the second is shown to people.
THEMES = [
    ("elegant-dark", "Elegant Dark"),
    ("light-brunch", "Light Brunch"),
    ("street-food", "Street Food"),
    ("beach-bar", "Beach Bar"),
    ("italian-light", "Italian Light"),
]


class Category(models.Model):
    name = models.CharField(max_length=80)
    # A category with a parent is a sub-category, e.g. Print & QR -> Table cards.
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
        # Shows "Print & QR › Table cards" in dropdowns, so sub-categories are easy to tell apart
        if self.parent:
            return f"{self.parent.name} › {self.name}"
        return self.name


class Item(models.Model):
    # PROTECT: a category that still has products cannot be deleted, so no product is lost
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="items")
    name = models.CharField(max_length=100)
    # Search looks in the name AND the description, as the brief asks
    description = models.TextField()
    # DecimalField, not FloatField: money must not have rounding errors
    price = models.DecimalField(
        max_digits=7,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    # ImageField needs Pillow; files are saved in media/items/
    image = models.ImageField(upload_to="items/")
    # Digital products (templates, services) need no delivery address
    is_digital = models.BooleanField(default=False)
    # Staff untick this to stop selling a product without deleting it
    is_available = models.BooleanField(default=True)
    # Filled only for menu templates: which design buying this product unlocks in Studio
    theme = models.CharField(max_length=20, choices=THEMES, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Rating(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="ratings")
    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name="ratings")
    stars = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    # Updated every time the user changes their rating
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "item"], name="one_rating_per_user_and_item"),
        ]

    def __str__(self):
        return f"{self.user} rated {self.item}: {self.stars}"


class ItemView(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="item_views")
    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name="views")
    viewed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-viewed_at"]

    def __str__(self):
        return f"{self.user} viewed {self.item}"