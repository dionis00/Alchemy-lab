from django.db import migrations


INGREDIENT_DESCRIPTIONS = {
    "Frostwire": "It's cold, it's sparking, and I don't think either of those should be happening.",
    "Weightless Ember": "Fire, but somehow the rock made it float. Make it make sense.",
    "Ironbark": "Looks like the moss got into the uranium again. At least the rock's glowing.",
    "Comet Glass": "That star was already falling apart. I just helped a little.",
}

RECIPE_TEXT = {
    "Conduct the cold spark": (
        "Wait, ice conducts electricity?",
        "Mix Liquid Ice, Blue Fire, and Static Water. If it starts buzzing, maybe step back.",
    ),
    "Light the weightless ember": (
        "The rock made it float?",
        "Put Blue Fire, Cloudstone, and Void Crystal together. If the ember floats off, well, there it goes.",
    ),
    "Grow a green alloy": (
        "Why is the moss glowing?",
        "Mix Uranium, Shadow Moss, and Cloudstone. Don't lick it. Actually, don't lick any of this.",
    ),
    "Catch a falling shard": (
        "A star, but make it glass",
        "Toss Rusted Star, Liquid Ice, and Void Crystal in together and see what survives the landing.",
    ),
}


def humanize_tier_two_content(apps, schema_editor):
    Ingredient = apps.get_model("laboratory", "Ingredient")
    Recipe = apps.get_model("laboratory", "Recipe")
    database = schema_editor.connection.alias

    for name, description in INGREDIENT_DESCRIPTIONS.items():
        Ingredient.objects.using(database).filter(name=name, tier=2).update(
            description=description
        )

    for old_title, (title, instructions) in RECIPE_TEXT.items():
        Recipe.objects.using(database).filter(title=old_title).update(
            title=title,
            instructions=instructions,
        )


class Migration(migrations.Migration):

    dependencies = [
        ("laboratory", "0005_seed_tier_two_ingredients"),
    ]

    operations = [
        migrations.RunPython(
            humanize_tier_two_content,
            migrations.RunPython.noop,
        ),
    ]
