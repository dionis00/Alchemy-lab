from django.db import migrations


TIER_TWO_CONTENT = [
    {
        "name": "Thunder Milk",
        "description": "It crackles in the jar. Probably don't pour it on cereal.",
        "title": "Why is the milk buzzing?",
        "instructions": "Mix Static Water, Blue Fire, and Uranium. If the jar starts humming, that's probably normal. Probably.",
        "ingredients": ["Static Water", "Blue Fire", "Uranium"],
    },
    {
        "name": "Moonroot",
        "description": "A little bit root, a little bit moon. Mostly dirt, honestly.",
        "title": "Did the moon grow roots?",
        "instructions": "Put Shadow Moss, Liquid Ice, and Rusted Star together. Give it a minute. Or a night. Hard to tell in here.",
        "ingredients": ["Shadow Moss", "Liquid Ice", "Rusted Star"],
    },
    {
        "name": "Dust Sprite",
        "description": "It was dust a second ago. Now it's making faces at me.",
        "title": "The dust is looking at me",
        "instructions": "Shake Blue Fire, Rusted Star, and Cloudstone together. If the dust waves, wave back.",
        "ingredients": ["Blue Fire", "Rusted Star", "Cloudstone"],
    },
    {
        "name": "Deepglass",
        "description": "You can see through it, but I'm not sure it sees through you.",
        "title": "What's on the other side?",
        "instructions": "Combine Void Crystal, Shadow Moss, and Static Water. Try not to stare into it for too long.",
        "ingredients": ["Void Crystal", "Shadow Moss", "Static Water"],
    },
    {
        "name": "Cinderstone",
        "description": "A warm little rock. It says it's fine. Rocks shouldn't talk.",
        "title": "The rock says it's fine",
        "instructions": "Mix Blue Fire, Liquid Ice, and Cloudstone. Carefully pick up the warm rock that appears.",
        "ingredients": ["Blue Fire", "Liquid Ice", "Cloudstone"],
    },
    {
        "name": "Starling Salt",
        "description": "It keeps trying to float back up to the sky.",
        "title": "A pinch of falling star",
        "instructions": "Stir Rusted Star, Uranium, and Static Water together. Keep a lid on it; it gets ideas.",
        "ingredients": ["Rusted Star", "Uranium", "Static Water"],
    },
    {
        "name": "Quiet Bloom",
        "description": "It opened up, then politely asked for some space.",
        "title": "The flower asked for quiet",
        "instructions": "Bring Shadow Moss, Void Crystal, and Liquid Ice together. Wait for the little bloom to open.",
        "ingredients": ["Shadow Moss", "Void Crystal", "Liquid Ice"],
    },
    {
        "name": "Gravity Jam",
        "description": "Spreads uphill. Sandwiches are now a safety concern.",
        "title": "Jam that goes the wrong way",
        "instructions": "Mash Cloudstone, Uranium, and Void Crystal into a jar. If it crawls up the spoon, let it.",
        "ingredients": ["Cloudstone", "Uranium", "Void Crystal"],
    },
]


def add_tier_two_discoveries(apps, schema_editor):
    Ingredient = apps.get_model("laboratory", "Ingredient")
    Recipe = apps.get_model("laboratory", "Recipe")
    database = schema_editor.connection.alias

    for content in TIER_TWO_CONTENT:
        result, _ = Ingredient.objects.using(database).get_or_create(
            name=content["name"],
            tier=2,
            defaults={"description": content["description"]},
        )
        inputs = list(
            Ingredient.objects.using(database).filter(
                name__in=content["ingredients"],
                tier=1,
            )
        )
        if len(inputs) != 3:
            raise RuntimeError(
                f"Expected three tier-1 ingredients for {content['name']}."
            )

        recipe, _ = Recipe.objects.using(database).get_or_create(
            title=content["title"],
            defaults={
                "instructions": content["instructions"],
                "result_id": result.pk,
            },
        )
        if recipe.result_id != result.pk:
            raise RuntimeError(f"Recipe {content['title']} has an unexpected result.")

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
        ("laboratory", "0006_humanize_tier_two_content"),
    ]

    operations = [
        migrations.RunPython(add_tier_two_discoveries, migrations.RunPython.noop),
    ]
