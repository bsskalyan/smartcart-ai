import pandas as pd
import streamlit as st

from utils.comparator import compare_product_list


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

pincode = st.text_input("Enter Pincode")
products_input = st.text_input("Enter Products with Quantity", placeholder="milk:2, bread:1")

if st.button("Search"):
    product_requests = parse_product_requests(products_input)

    if not product_requests:
        st.warning("Please enter at least one product")
    else:
        matched_items, totals = compare_product_list(product_requests)

        if matched_items:
            item_df = pd.DataFrame(matched_items)[
                ["Platform", "Requested Product", "Matched Product", "Unit Price", "Quantity", "Item Total", "Delivery"]
            ]

            st.subheader("Item Price Details")
            st.table(item_df)

            summary_df = pd.DataFrame(totals)[
                ["Platform", "Total Price", "Items Found", "Delivery", "Best", "Savings"]
            ]

            st.subheader("Platform Comparison")
            st.table(summary_df)

            best_rows = [row for row in totals if row["Best"] == "Best"]
            if best_rows:
                best_row = best_rows[0]
                st.success(
                    f"Best platform: {best_row['Platform']} at Rs {best_row['Total Price']}"
                )
                st.info(f"You save Rs {best_row['Savings']} compared to the highest total price")
            else:
                st.warning("No single platform has all requested products")
        else:
            st.warning("No products found")
