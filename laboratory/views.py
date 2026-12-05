from decimal import Decimal

from django.contrib import messages
from django.db import transaction
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from .models import Experiment, Ingredient, Inventory, Recipe


def _initialize_tier_one_inventory():
    with transaction.atomic():
        for ingredient in Ingredient.objects.filter(tier=1):
            Inventory.objects.get_or_create(
                ingredient=ingredient,
                defaults={"quantity": Decimal("1000"), "unit": "items"},
            )


def _try_merge(raw_ingredient_ids):
    if len(raw_ingredient_ids) != 3 or len(set(raw_ingredient_ids)) != 3:
        return None, "Choose three different ingredients before experimenting."

    try:
        ingredient_ids = {int(ingredient_id) for ingredient_id in raw_ingredient_ids}
    except (TypeError, ValueError):
        return None, "One of the selected ingredients is invalid."

    with transaction.atomic():
        ingredients = list(Ingredient.objects.filter(pk__in=ingredient_ids))
        if len(ingredients) != 3:
            return None, "One of the selected ingredients is no longer available."

        stock = {
            item.ingredient_id: item
            for item in Inventory.objects.select_for_update().filter(
                ingredient_id__in=ingredient_ids
            )
        }
        if any(
            ingredient_id not in stock or stock[ingredient_id].quantity < 1
            for ingredient_id in ingredient_ids
        ):
            return None, "You need at least one of each selected ingredient."

        recipe = None
        for candidate in (
            Recipe.objects.filter(
                ingredients__in=ingredients,
                result__isnull=False,
            )
            .distinct()
            .select_related("result")
        ):
            if set(candidate.ingredients.values_list("pk", flat=True)) == ingredient_ids:
                recipe = candidate
                break

        if recipe is None:
            return None, "Nothing new formed. Try a different combination."

        for ingredient_id in ingredient_ids:
            stock[ingredient_id].quantity -= 1
            stock[ingredient_id].save(update_fields=["quantity"])

        result_inventory, _ = Inventory.objects.get_or_create(
            ingredient=recipe.result,
            defaults={"quantity": Decimal("0"), "unit": "items"},
        )
        result_inventory.quantity += 1
        result_inventory.save(update_fields=["quantity"])
        Experiment.objects.create(
            name=recipe.title,
            recipe=recipe,
            result=f"Created {recipe.result.name}.",
        )

    return recipe.result.name, None


@require_http_methods(["GET", "POST"])
def laboratory(request):
    _initialize_tier_one_inventory()

    if request.method == "POST":
        result, error = _try_merge(request.POST.getlist("ingredients"))
        if error:
            messages.error(request, error)
        else:
            messages.success(request, f"Success! You created {result}.")
            return redirect("laboratory")

    inventory = (
        Inventory.objects.filter(quantity__gt=0)
        .select_related("ingredient")
        .order_by("ingredient__tier", "ingredient__name")
    )
    return render(
        request,
        "laboratory/game.html",
        {
            "inventory": inventory,
            "active_tab": "merge" if request.method == "POST" else "inventory",
        },
    )
