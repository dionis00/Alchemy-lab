from django.db import migrations


TIER_ONE_INGREDIENTS = [
    ("Liquid Ice", "wdym liquid ice..?"),
    ("Blue Fire", "i think that should create dust"),
    ("Void Crystal", "just put the fries in the bag bro"),
    ("Uranium", "warning: contains uranium"),
    ("Shadow Moss", "it grows in places where sunlight gave up"),
    ("Cloudstone", "rock but lighter, somehow"),
    ("Static Water", "it tastes like electricity"),
    (
        "Rusted Star",
        "is it a bird? is it a plane? nvm it's a star flying down the streets",
    ),
]

TIER_TWO_CONTENT = [
    {
        "name": "Frostwire",
        "description": "Cold enough to carry a spark.",
        "recipe_title": "Conduct the cold spark",
        "instructions": "Bring Liquid Ice, Blue Fire, and Static Water together to form Frostwire.",
        "ingredients": ["Liquid Ice", "Blue Fire", "Static Water"],
    },
    {
        "name": "Weightless Ember",
        "description": "A spark that forgot how to fall.",
        "recipe_title": "Light the weightless ember",
        "instructions": "Combine Blue Fire, Cloudstone, and Void Crystal to create Weightless Ember.",
        "ingredients": ["Blue Fire", "Cloudstone", "Void Crystal"],
    },
    {
        "name": "Ironbark",
        "description": "A stubborn alloy with a faint green glow.",
        "recipe_title": "Grow a green alloy",
        "instructions": "Blend Uranium, Shadow Moss, and Cloudstone to grow Ironbark.",
        "ingredients": ["Uranium", "Shadow Moss", "Cloudstone"],
    },
    {
        "name": "Comet Glass",
        "description": "A shard of night caught mid-fall.",
        "recipe_title": "Catch a falling shard",
        "instructions": "Fuse Rusted Star, Liquid Ice, and Void Crystal into Comet Glass.",
        "ingredients": ["Rusted Star", "Liquid Ice", "Void Crystal"],
    },
]


def seed_tier_two_ingredients(apps, schema_editor):
    Ingredient = apps.get_model("laboratory", "Ingredient")
    Recipe = apps.get_model("laboratory", "Recipe")
    database = schema_editor.connection.alias

    for name, description in TIER_ONE_INGREDIENTS:
        Ingredient.objects.using(database).get_or_create(
            name=name,
            tier=1,
            defaults={"description": description},
        )

    for content in TIER_TWO_CONTENT:
        result, _ = Ingredient.objects.using(database).get_or_create(
            name=content["name"],
            tier=2,
            defaults={
                "description": content["description"],
            },
        )

        ingredient_records = list(
            Ingredient.objects.using(database).filter(
                name__in=content["ingredients"],
                tier=1,
            )
        )
        if len(ingredient_records) != 3:
            raise RuntimeError(
                f"Expected three tier-1 ingredients for {content['name']}."
            )

        recipe, _ = Recipe.objects.using(database).get_or_create(
            title=content["recipe_title"],
            defaults={
                "instructions": content["instructions"],
                "result_id": result.pk,
            },
        )
        if recipe.result_id != result.pk:
            raise RuntimeError(
                f"Recipe {content['recipe_title']} has an unexpected result."
            )

        existing_ingredient_ids = set(
            recipe.ingredients.using(database).values_list("pk", flat=True)
        )
        ingredient_ids = {ingredient.pk for ingredient in ingredient_records}
        if existing_ingredient_ids and existing_ingredient_ids != ingredient_ids:
            raise RuntimeError(
                f"Recipe {content['recipe_title']} has unexpected ingredients."
            )
        if not existing_ingredient_ids:
            recipe.ingredients.add(*ingredient_records)


class Migration(migrations.Migration):

    dependencies = [
        ("laboratory", "0004_inventory_unique_inventory_per_ingredient"),
    ]

    operations = [
        migrations.RunPython(seed_tier_two_ingredients, migrations.RunPython.noop),
    ]
