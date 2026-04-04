import json

from utils.matcher import match_product


SOURCES = {
    "Blinkit": "data/blinkit.json",
    "Instamart": "data/instamart.json",
    "Amazon": "data/amazon.json",
    "Zepto": "data/zetpo.json",
}


def load_data(file):
    with open(file, "r") as f:
        return json.load(f)


def find_best_match(products, requested_product):
    matches = [item for item in products if match_product(requested_product, item["name"])]
    if not matches:
        return None
    return min(matches, key=lambda item: item["price"])


def compare_products(product_name):
    results = []

    for platform, path in SOURCES.items():
        products = load_data(path)
        best_match = find_best_match(products, product_name)

        if best_match:
            results.append(
                {
                    "Platform": platform,
                    "Product": best_match["name"],
                    "Price": best_match["price"],
                    "Delivery": best_match["delivery"],
                }
            )

    return sorted(results, key=lambda row: row["Price"])


def compare_product_list(product_requests):
    matched_items = []
    platform_totals = []

    for platform, path in SOURCES.items():
        products = load_data(path)
        total_price = 0
        items_found = 0
        delivery = "-"

        for request in product_requests:
            requested_product = request["name"]
            quantity = request["quantity"]
            best_match = find_best_match(products, requested_product)

            if best_match:
                item_total = best_match["price"] * quantity
                matched_items.append(
                    {
                        "Platform": platform,
                        "Requested Product": requested_product,
                        "Matched Product": best_match["name"],
                        "Unit Price": best_match["price"],
                        "Quantity": quantity,
                        "Item Total": item_total,
                        "Delivery": best_match["delivery"],
                    }
                )
                total_price += item_total
                items_found += 1
                delivery = best_match["delivery"]

        platform_totals.append(
            {
                "Platform": platform,
                "Total Price": total_price,
                "Items Found": items_found,
                "Delivery": delivery,
                "Matched Items": matched_items_for_platform(matched_items, platform),
            }
        )

    complete_platforms = [
        row for row in platform_totals if row["Items Found"] == len(product_requests)
    ]

    best_total = 0
    highest_total = 0

    if complete_platforms:
        best_total = min(row["Total Price"] for row in complete_platforms)
        highest_total = max(row["Total Price"] for row in complete_platforms)

    for row in platform_totals:
        is_complete = row["Items Found"] == len(product_requests)
        row["Best"] = "Best" if complete_platforms and row["Total Price"] == best_total and is_complete else ""
        row["Savings"] = highest_total - row["Total Price"] if is_complete else 0

    platform_totals.sort(
        key=lambda row: (row["Items Found"] != len(product_requests), row["Total Price"])
    )

    return matched_items, platform_totals


def matched_items_for_platform(matched_items, platform):
    return [
        item["Matched Product"]
        for item in matched_items
        if item["Platform"] == platform
    ]
