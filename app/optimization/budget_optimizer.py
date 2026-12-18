class BudgetOptimizer:

    def calculate_total(self, basket):

        return round(
            sum(
                item["total_price"]
                for item in basket
            ),
            2
        )

    def calculate_remaining(self, budget, total):

        return round(budget - total, 2)

    def validate_budget(self, budget, total):

        return total <= budget

    def generate_report(self, budget, basket):

        total = self.calculate_total(basket)

        remaining = self.calculate_remaining(
            budget,
            total
        )

        return {
            "budget": budget,
            "total_cost": total,
            "remaining_budget": remaining,
            "within_budget": remaining >= 0
        }