from django.db import migrations


TIER_TWO_CONTENT = [
    {
        "name": "Steamglass",
        "description": "A window into a very foggy room.",
        "title": "The window won't stop fogging up",
        "instructions": "Mix Liquid Ice, Static Water, and Cloudstone. Wipe the glass. It fogs up again.",
        "ingredients": ["Liquid Ice", "Static Water", "Cloudstone"],
    },
    {
        "name": "Glitch Pollen",
        "description": "It sneezes when you get too close. Pollen shouldn't sneeze.",
        "title": "The pollen sneezed",
        "instructions": "Shake Uranium, Void Crystal, and Rusted Star together. If the pollen sneezes, say bless you.",
        "ingredients": ["Uranium", "Void Crystal", "Rusted Star"],
    },
    {
        "name": "Pocket Dusk",
        "description": "A little bit of evening you can keep in your coat.",
        "title": "It's getting dark in my pocket",
        "instructions": "Bring Shadow Moss, Cloudstone, and Rusted Star together. Don't leave the dusk in your pocket overnight.",
        "ingredients": ["Shadow Moss", "Cloudstone", "Rusted Star"],
    },
    {
        "name": "Soggy Spark",
        "description": "Still sparking. Somehow also damp.",
        "title": "The spark got wet",
        "instructions": "Combine Static Water, Liquid Ice, and Uranium. Dry the jar before putting it back.",
        "ingredients": ["Static Water", "Liquid Ice", "Uranium"],
    },
]

TIER_THREE_CONTENT = [
    {
        "name": "Stormcore",
        "description": "A whole thunderstorm, somehow, in a very small rock.",
        "title": "There's weather in the rock",
        "instructions": "Put Thunder Milk, Frostwire, and Comet Glass together. If you hear thunder, that's the core settling in.",
        "ingredients": ["Thunder Milk", "Frostwire", "Comet Glass"],
    },
    {
        "name": "Night Orchard",
        "description": "The fruit only ripens after the lab lights go out.",
        "title": "Something's growing after hours",
        "instructions": "Combine Moonroot, Quiet Bloom, and Deepglass. Best check on it tomorrow.",
        "ingredients": ["Moonroot", "Quiet Bloom", "Deepglass"],
    },
    {
        "name": "Pocket Singularity",
        "description": "It keeps trying to fold the lab coat into itself.",
        "title": "The pocket is smaller on the inside",
        "instructions": "Mix Gravity Jam, Ironbark, and Cinderstone. Keep it away from your pockets. That's how it got its name.",
        "ingredients": ["Gravity Jam", "Ironbark", "Cinderstone"],
    },
    {
        "name": "Star Chorus",
        "description": "Three little stars singing the same slightly-off tune.",
        "title": "The stars are humming again",
        "instructions": "Bring Starling Salt, Dust Sprite, and Weightless Ember together. Humming along is optional.",
        "ingredients": ["Starling Salt", "Dust Sprite", "Weightless Ember"],
    },
]


def add_discoveries(apps, schema_editor):
    Ingredient = apps.get_model("laboratory", "Ingredient")
    Recipe = apps.get_model("laboratory", "Recipe")
    database = schema_editor.connection.alias

    for tier, content_list in (
        (2, TIER_TWO_CONTENT),
        (3, TIER_THREE_CONTENT),
    ):
        input_tier = tier - 1
        for content in content_list:
            result, _ = Ingredient.objects.using(database).get_or_create(
                name=content["name"],
                tier=tier,
                defaults={"description": content["description"]},
            )
            inputs = list(
                Ingredient.objects.using(database).filter(
                    name__in=content["ingredients"],
                    tier=input_tier,
                )
            )
            if len(inputs) != 3:
                raise RuntimeError(
                    f"Expected three tier-{input_tier} ingredients for {content['name']}."
                )

            recipe, _ = Recipe.objects.using(database).get_or_create(
                title=content["title"],
                defaults={
                    "instructions": content["instructions"],
                    "result_id": result.pk,
                },
            )
            if recipe.result_id != result.pk:
                raise RuntimeError(
                    f"Recipe {content['title']} has an unexpected result."
                )

            expected_ids = {ingredient.pk for ingredient in inputs}
            existing_ids = set(
                recipe.ingredients.using(database).values_list("pk", flat=True)
            )
            if existing_ids and existing_ids != expected_ids:
                raise RuntimeError(
                    f"Recipe {content['title']} has unexpected ingredients."
                )
            if not existing_ids:
                recipe.ingredients.add(*inputs)


class Migration(migrations.Migration):

    dependencies = [
        ("laboratory", "0009_alter_ingredient_icon"),
    ]

    operations = [
        migrations.RunPython(add_discoveries, migrations.RunPython.noop),
    ]
