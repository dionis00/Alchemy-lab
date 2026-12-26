from django.db import models

# Create your models here.
class Ingredient(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    tier = models.IntegerField(default=1, choices=[(1, 'Tier 1'), (2, 'Tier 2'), (3, 'Tier 3'), (4, 'Tier 4')])
    icon = models.ImageField(default=None, upload_to='ingredient_icons/', blank=True, null=True)

    def __str__(self):
        return self.name


class Recipe(models.Model):
    title = models.CharField(max_length=210)
    ingredients = models.ManyToManyField(Ingredient, related_name='recipes')
    instructions = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    result = models.ForeignKey(Ingredient, on_delete=models.CASCADE, related_name='created_recipes', null=True, blank=True)

    def __str__(self):
        return self.title


class Experiment(models.Model):
    name = models.CharField(max_length=210)
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE, related_name='experiments', null=True, blank=True)
    conducted_at = models.DateTimeField(auto_now_add=True)
    result = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Inventory(models.Model):
    ingredient = models.ForeignKey(Ingredient, on_delete=models.CASCADE, related_name='inventory')
    quantity = models.DecimalField(max_digits=16, decimal_places=2, default=0)
    unit = models.CharField(max_length=50)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['ingredient'], name='unique_inventory_per_ingredient'),
        ]

    def __str__(self):
        return f"{self.quantity} {self.unit} of {self.ingredient.name}"