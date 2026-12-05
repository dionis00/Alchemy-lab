from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import Ingredient, Recipe, Experiment, Inventory

admin.site.register(Ingredient)
admin.site.register(Recipe)
admin.site.register(Experiment)
admin.site.register(Inventory)