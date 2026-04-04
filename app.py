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
st.caption("Compare basket prices, delivery speed, and overall value across platforms")

pincode = st.text_input("Enter Pincode")
products_input = st.text_input("Enter Products with Quantity", placeholder="milk:2, bread:1")

if st.button("Search"):
    product_requests = parse_product_requests(products_input)

    if not product_requests:
        st.warning("Please enter at least one product")
    else:
        matched_items, totals = compare_product_list(product_requests)

        if matched_items:
            st.subheader("🛒 Item Price Details")
            item_df = pd.DataFrame(matched_items)[
                ["Platform", "Requested Product", "Matched Product", "Unit Price", "Quantity", "Item Total", "Delivery"]
            ]
            item_df = item_df.sort_values(by=["Platform", "Requested Product"]).reset_index(drop=True)
            st.table(item_df)

            summary_df = pd.DataFrame(totals)[
                ["Platform", "Total Price", "Items Found", "Delivery", "Best", "Recommended", "Savings"]
            ]
            summary_df = summary_df.sort_values(by=["Items Found", "Total Price"], ascending=[False, True]).reset_index(drop=True)
            summary_df["Total Price"] = summary_df["Total Price"].apply(lambda value: f"Rs {value}")
            summary_df["Savings"] = summary_df["Savings"].apply(lambda value: f"Rs {value}")

            st.subheader("📊 Platform Comparison")
            st.table(summary_df)

            best_rows = [row for row in totals if row["Best"] == "Best"]
            recommended_rows = [row for row in totals if row["Recommended"] == "Recommended"]

            if recommended_rows:
                recommended_row = recommended_rows[0]
                st.success(
                    f"⭐ Best overall value: {recommended_row['Platform']} | Rs {recommended_row['Total Price']} | {recommended_row['Delivery']}"
                )

            if best_rows:
                best_row = best_rows[0]
                st.success(
                    f"💰 Cheapest complete basket: {best_row['Platform']} at Rs {best_row['Total Price']}"
                )
                st.info(f"🎉 You save Rs {best_row['Savings']} compared to the highest complete basket")
            else:
                st.warning("⚠️ No single platform has all requested products")
        else:
            st.warning("🔍 No products found")
