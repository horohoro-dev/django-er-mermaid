from django.db import models


class Tag(models.Model):
    """Catalog tag (same class name as data.Tag)"""

    name = models.CharField(max_length=50, help_text="Tag name")


class Product(models.Model):
    """Product with a catalog tag"""

    name = models.CharField(max_length=100, help_text="Product name")
    tag = models.ForeignKey(Tag, on_delete=models.CASCADE, help_text="Tag")
