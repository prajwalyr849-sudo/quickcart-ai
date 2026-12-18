from math import ceil
from itertools import product


class BasketOptimizer:

    def __init__(self):

        self.excess_penalty = 0.01


    def generate_options(
        self,
        requirement,
        products
    ):

        options = []

        for item in products:

            if item.pack_unit.lower() != requirement.unit.lower():
                continue

            minimum_packs = ceil(
                requirement.quantity / item.pack_quantity
            )

            minimum_packs = max(1, minimum_packs)

            if minimum_packs > item.available_packs:
                continue

            maximum_packs = min(
                item.available_packs,
                minimum_packs + 20
            )

            for packs in range(
                minimum_packs,
                maximum_packs + 1
            ):

                supplied = (
                    packs * item.pack_quantity
                )

                excess = max(
                    0,
                    supplied - requirement.quantity
                )

                cost = packs * item.price

                options.append({

                    "product": item,

                    "packs": packs,

                    "supplied": supplied,

                    "cost": cost,

                    "excess": excess

                })

        return options


    def optimize(
        self,
        requirements,
        matched_products,
        budget
    ):

        option_groups = []

        missing_items = []

        for requirement in requirements:

            products = matched_products.get(
                requirement.ingredient.lower(),
                []
            )

            options = self.generate_options(
                requirement,
                products
            )

            if not options:

                missing_items.append(
                    requirement.ingredient
                )

            else:

                options.sort(
                    key=lambda x: (
                        x["cost"],
                        x["excess"]
                    )
                )

                option_groups.append(
                    (requirement, options[:12])
                )

        if not option_groups:

            return [], missing_items, 0, False

        best_solution = None

        cheapest_solution = None

        combinations = product(
            *[
                options
                for _, options in option_groups
            ]
        )

        for combination in combinations:

            total_cost = sum(
                option["cost"]
                for option in combination
            )

            excess = sum(
                option["excess"]
                for option in combination
            )

            score = (
                total_cost
                + self.excess_penalty * excess
            )

            solution = (
                score,
                total_cost,
                combination
            )

            if (
                cheapest_solution is None
                or solution[:2] < cheapest_solution[:2]
            ):

                cheapest_solution = solution

            if total_cost <= budget:

                if (
                    best_solution is None
                    or solution[:2] < best_solution[:2]
                ):

                    best_solution = solution

        selected = best_solution or cheapest_solution

        basket = []

        for (requirement, _), option in zip(
            option_groups,
            selected[2]
        ):

            item = option["product"]

            basket.append({

                "product_id": item.product_id,

                "product_name": item.name,

                "ingredient": requirement.ingredient,

                "packs": option["packs"],

                "required_quantity": requirement.quantity,

                "supplied_quantity": option["supplied"],

                "unit": requirement.unit,

                "price": item.price,

                "total_price": option["cost"]

            })

        within_budget = (
            selected[1] <= budget
        )

        return (
            basket,
            missing_items,
            round(selected[1], 2),
            within_budget
        )