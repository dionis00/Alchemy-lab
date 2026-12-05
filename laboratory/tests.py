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
