import pandas as pd
import streamlit as st

from utils.comparator import compare_product_list, get_recommended_platform, optimize_split_basket


def parse_product_requests(products_input):
    product_requests = []

    for raw_item in products_input.split(","):
        item = raw_item.strip()
        if not item:
            continue

        parts = item.rsplit(":", 1)
        if len(parts) == 2 and parts[1].strip().isdigit():
            name = parts[0].strip()
            quantity = int(parts[1].strip())
        else:
            name = item
            quantity = 1

        if name and quantity > 0:
            product_requests.append({"name": name, "quantity": quantity})

    return product_requests


st.title("SmartCart AI")
st.caption("Compare basket prices, delivery speed, and overall value across platforms")

pincode = st.text_input("Enter Pincode")
products_input = st.text_input("Enter Products with Quantity", placeholder="milk:2, bread:1")
recommendation_mode = st.selectbox("Recommendation Mode", ["Cheapest", "Fastest", "Best Value"])

if st.button("Search"):
    product_requests = parse_product_requests(products_input)

    if not product_requests:
        st.warning("Please enter at least one product")
    else:
        matched_items, totals = compare_product_list(product_requests)
        optimized_items, optimized_total = optimize_split_basket(product_requests)

        if matched_items:
            st.subheader("Item Price Details")
            item_df = pd.DataFrame(matched_items)[
                ["Platform", "Requested Product", "Matched Product", "Unit Price", "Quantity", "Item Total", "Delivery"]
            ]
            item_df = item_df.sort_values(by=["Platform", "Requested Product"]).reset_index(drop=True)
            st.table(item_df)

            recommended_row = get_recommended_platform(
                totals,
                len(product_requests),
                recommendation_mode,
            )

            for row in totals:
                row["Recommended"] = (
                    recommendation_mode
                    if recommended_row and row["Platform"] == recommended_row["Platform"]
                    else ""
                )

            summary_df = pd.DataFrame(totals)[
                ["Platform", "Total Price", "Items Found", "Delivery", "Best", "Recommended", "Savings"]
            ]
            summary_df = summary_df.sort_values(
                by=["Items Found", "Total Price"],
                ascending=[False, True],
            ).reset_index(drop=True)
            summary_df["Total Price"] = summary_df["Total Price"].apply(lambda value: f"Rs {value}")
            summary_df["Savings"] = summary_df["Savings"].apply(lambda value: f"Rs {value}")

            st.subheader("Platform Comparison")
            st.table(summary_df)

            if optimized_items:
                optimized_df = pd.DataFrame(optimized_items)[
                    ["Requested Product", "Matched Product", "Platform", "Unit Price", "Quantity", "Item Total", "Delivery"]
                ]
                optimized_df = optimized_df.sort_values(by=["Requested Product"]).reset_index(drop=True)

                st.subheader("Optimized Basket Plan")
                st.table(optimized_df)

                complete_totals = [row for row in totals if row["Items Found"] == len(product_requests)]
                best_single_platform_total = min(
                    [row["Total Price"] for row in complete_totals],
                    default=0,
                )
                optimized_savings = best_single_platform_total - optimized_total if best_single_platform_total else 0

                st.success(f"Optimized basket total: Rs {optimized_total}")
                if best_single_platform_total:
                    st.info(f"Savings vs best single platform: Rs {optimized_savings}")

            best_rows = [row for row in totals if row["Best"] == "Best"]

            if recommended_row:
                st.success(
                    f"Recommended ({recommendation_mode}): {recommended_row['Platform']} | Rs {recommended_row['Total Price']} | {recommended_row['Delivery']}"
                )

            if best_rows:
                best_row = best_rows[0]
                st.success(
                    f"Cheapest complete basket: {best_row['Platform']} at Rs {best_row['Total Price']}"
                )
                st.info(f"You save Rs {best_row['Savings']} compared to the highest complete basket")
            else:
                st.warning("No single platform has all requested products")
        else:
            st.warning("No products found")
