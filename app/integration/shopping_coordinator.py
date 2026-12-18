from app.optimization.basket_optimizer import BasketOptimizer

from app.optimization.budget_optimizer import BudgetOptimizer


class ShoppingCoordinator:

    def __init__(self):

        self.basket_optimizer = BasketOptimizer()

        self.budget_optimizer = BudgetOptimizer()

    def generate_shopping_basket(
        self,
        requirements,
        matched_products,
        budget
    ):

        (
            basket,
            missing_items,
            total,
            within_budget
        ) = self.basket_optimizer.optimize(
            requirements,
            matched_products,
            budget
        )

        budget_report = self.budget_optimizer.generate_report(
            budget,
            basket
        )

        complete = (
            len(missing_items) == 0
            and len(basket) == len(requirements)
        )

        return {
            "status": (
                "success"
                if complete and within_budget
                else "partial"
            ),

            "basket": basket,

            "missing_items": missing_items,

            "budget_report": budget_report,

            "complete": complete,

            "within_budget": within_budget
        }