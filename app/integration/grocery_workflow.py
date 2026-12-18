from app.grocery_understanding.quantity_normalizer import (
    calculate_purchase_quantity,
)
from app.integration.shopping_coordinator import ShoppingCoordinator
from app.schemas.basket_schema import Requirement


class GroceryWorkflow:

    def __init__(self):
        self.coordinator = ShoppingCoordinator()

    def prepare_requirements(self, grocery_items):
        requirements = []
        quantity_details = {}

        for item in grocery_items:
            result = calculate_purchase_quantity(
                required_quantity=item["required_quantity"],
                required_unit=item["required_unit"],
                pantry_quantity=item.get("pantry_quantity", 0),
                pantry_unit=item.get("pantry_unit"),
            )

            quantity_details[item["ingredient"]] = result

            if result["remaining_quantity"] > 0:
                requirements.append(
                    Requirement(
                        ingredient=item["ingredient"],
                        quantity=result["remaining_quantity"],
                        unit=result["required_unit"],
                    )
                )

        return requirements, quantity_details

    def generate_shopping_basket(
        self,
        grocery_items,
        matched_products,
        budget,
    ):
        requirements, quantity_details = (
            self.prepare_requirements(grocery_items)
        )

        result = self.coordinator.generate_shopping_basket(
            requirements,
            matched_products,
            budget,
        )

        result["quantity_details"] = quantity_details

        return result