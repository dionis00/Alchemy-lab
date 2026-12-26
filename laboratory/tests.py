from django.test import TestCase

from .models import Experiment, Ingredient, Inventory, Recipe


class LaboratoryViewTests(TestCase):
    def setUp(self):
        self.water = Ingredient.objects.create(name="Still Water", tier=1)
        self.ash = Ingredient.objects.create(name="Cold Ash", tier=1)
        self.moss = Ingredient.objects.create(name="Dusk Moss", tier=1)
        self.result = Ingredient.objects.create(name="Glass Bloom", tier=2)

    def test_inventory_page_grants_one_thousand_of_each_tier_one_ingredient(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Still Water")
        self.assertEqual(
            Inventory.objects.get(ingredient=self.water).quantity,
            1000,
        )
        self.assertEqual(
            Inventory.objects.get(ingredient=self.ash).quantity,
            1000,
        )
        self.assertEqual(
            Inventory.objects.get(ingredient=self.moss).quantity,
            1000,
        )
        self.assertFalse(Inventory.objects.filter(ingredient=self.result).exists())

    def test_exact_three_ingredient_recipe_consumes_inputs_and_adds_result(self):
        recipe = Recipe.objects.create(
            title="A clear beginning",
            instructions="Combine gently.",
            result=self.result,
        )
        recipe.ingredients.add(self.water, self.ash, self.moss)
        self.client.get("/")

        response = self.client.post(
            "/",
            {"ingredients": [self.water.pk, self.ash.pk, self.moss.pk]},
        )

        self.assertRedirects(response, "/")
        self.assertEqual(Inventory.objects.get(ingredient=self.water).quantity, 999)
        self.assertEqual(Inventory.objects.get(ingredient=self.ash).quantity, 999)
        self.assertEqual(Inventory.objects.get(ingredient=self.moss).quantity, 999)
        self.assertEqual(Inventory.objects.get(ingredient=self.result).quantity, 1)
        self.assertEqual(Experiment.objects.get(recipe=recipe).result, "Created Glass Bloom.")

    def test_unknown_combination_does_not_consume_ingredients(self):
        self.client.get("/")

        response = self.client.post(
            "/",
            {"ingredients": [self.water.pk, self.ash.pk, self.moss.pk]},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Nothing new formed")
        self.assertEqual(Inventory.objects.get(ingredient=self.water).quantity, 1000)
        self.assertFalse(Inventory.objects.filter(ingredient=self.result).exists())
        self.assertFalse(Experiment.objects.exists())

    def test_seeded_tier_two_ingredients_have_three_tier_one_recipe_inputs(self):
        names = (
            "Frostwire",
            "Weightless Ember",
            "Ironbark",
            "Comet Glass",
            "Thunder Milk",
            "Moonroot",
            "Dust Sprite",
            "Deepglass",
            "Cinderstone",
            "Starling Salt",
            "Quiet Bloom",
            "Gravity Jam",
            "Steamglass",
            "Glitch Pollen",
            "Pocket Dusk",
            "Soggy Spark",
        )
        combinations = set()
        for name in names:
            with self.subTest(ingredient=name):
                result = Ingredient.objects.get(name=name, tier=2)
                recipe = Recipe.objects.get(result=result)
                inputs = list(recipe.ingredients.all())

                self.assertEqual(len(inputs), 3)
                self.assertEqual(len({ingredient.pk for ingredient in inputs}), 3)
                self.assertTrue(all(ingredient.tier == 1 for ingredient in inputs))
                combinations.add(frozenset(ingredient.pk for ingredient in inputs))

        self.assertEqual(len(combinations), len(names))

    def test_seeded_tier_three_ingredients_use_three_distinct_tier_two_inputs(self):
        names = (
            "Stormcore",
            "Night Orchard",
            "Pocket Singularity",
            "Star Chorus",
        )
        for name in names:
            with self.subTest(ingredient=name):
                result = Ingredient.objects.get(name=name, tier=3)
                recipe = Recipe.objects.get(result=result)
                inputs = list(recipe.ingredients.all())

                self.assertEqual(len(inputs), 3)
                self.assertEqual(len({ingredient.pk for ingredient in inputs}), 3)
                self.assertTrue(all(ingredient.tier == 2 for ingredient in inputs))

    def test_tier_three_recipe_can_be_crafted_from_tier_two_inventory(self):
        result = Ingredient.objects.get(name="Stormcore", tier=3)
        recipe = Recipe.objects.get(result=result)
        inputs = list(recipe.ingredients.all())
        for ingredient in inputs:
            Inventory.objects.create(
                ingredient=ingredient,
                quantity=1,
                unit="items",
            )

        response = self.client.post(
            "/",
            {"ingredients": [ingredient.pk for ingredient in inputs]},
        )

        self.assertRedirects(response, "/")
        for ingredient in inputs:
            self.assertEqual(
                Inventory.objects.get(ingredient=ingredient).quantity,
                0,
            )
        self.assertEqual(Inventory.objects.get(ingredient=result).quantity, 1)

    def test_seeded_recipe_can_be_crafted_in_game(self):
        result = Ingredient.objects.get(name="Frostwire", tier=2)
        recipe = Recipe.objects.get(result=result)
        ingredient_ids = list(recipe.ingredients.values_list("pk", flat=True))
        self.client.get("/")

        response = self.client.post("/", {"ingredients": ingredient_ids})

        self.assertRedirects(response, "/")
        for ingredient_id in ingredient_ids:
            self.assertEqual(
                Inventory.objects.get(ingredient_id=ingredient_id).quantity,
                999,
            )
        self.assertEqual(Inventory.objects.get(ingredient=result).quantity, 1)
