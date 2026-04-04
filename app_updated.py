import pandas as pd
import streamlit as st

from utils.comparator import (
    compare_product_list,
    get_recommended_platform,
    optimize_basket,
    optimize_split_basket,
)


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


def format_currency(value):
    return f"Rs {value}"


st.set_page_config(page_title="SmartCart AI", page_icon="🛒", layout="wide")

st.title("🛒 SmartCart AI")
st.caption("Compare basket prices and find the smartest way to buy your cart.")

with st.container(border=True):
    st.subheader("🧾 Basket Input")
    col1, col2, col3 = st.columns([1, 2, 1])

    with col1:
        pincode = st.text_input("Pincode")

    with col2:
        products_input = st.text_input(
            "Products with Quantity",
            placeholder="milk:2, bread:1",
        )

    with col3:
        recommendation_mode = st.selectbox(
            "Recommendation Mode",
            ["Cheapest", "Fastest", "Best Value"],
        )

search_clicked = st.button("🔎 Compare Basket", use_container_width=True)

if search_clicked:
    product_requests = parse_product_requests(products_input)

    if not product_requests:
        st.warning("⚠️ Please enter at least one product.")
    else:
        matched_items, totals = compare_product_list(product_requests)
        optimized_split_items, optimized_split_summary = optimize_split_basket(product_requests)

        expanded_product_list = []
        for request in product_requests:
            expanded_product_list.extend([request["name"]] * request["quantity"])

        optimized_items, total_optimized_cost = optimize_basket(expanded_product_list)

        if matched_items:
            recommended_row = get_recommended_platform(
                totals,
                len(product_requests),
                recommendation_mode,
            )
            best_row = next((row for row in totals if row["Best"] == "Best"), None)

            for row in totals:
                row["Recommended"] = (
                    recommendation_mode
                    if recommended_row and row["Platform"] == recommended_row["Platform"]
                    else ""
                )

            st.subheader("📊 Platform Comparison")
            comparison_df = pd.DataFrame(totals)[
                [
                    "Platform",
                    "Subtotal",
                    "Delivery Fee",
                    "Discount",
                    "Final Payable",
                    "Items Found",
                    "Delivery",
                    "Best",
                    "Recommended",
                    "Savings",
                ]
            ]
            comparison_df = comparison_df.sort_values(
                by=["Items Found", "Final Payable"],
                ascending=[False, True],
            ).reset_index(drop=True)
            comparison_df["Subtotal"] = comparison_df["Subtotal"].apply(format_currency)
            comparison_df["Delivery Fee"] = comparison_df["Delivery Fee"].apply(format_currency)
            comparison_df["Discount"] = comparison_df["Discount"].apply(format_currency)
            comparison_df["Final Payable"] = comparison_df["Final Payable"].apply(format_currency)
            comparison_df["Savings"] = comparison_df["Savings"].apply(format_currency)
            st.dataframe(comparison_df, use_container_width=True, hide_index=True)

            st.subheader("🧠 Optimized Basket Plan")
            optimized_df = pd.DataFrame(optimized_items)[
                ["Product", "Platform", "Price"]
            ]
            optimized_df["Price"] = optimized_df["Price"].apply(format_currency)
            st.dataframe(optimized_df, use_container_width=True, hide_index=True)

            summary_col1, summary_col2, summary_col3 = st.columns(3)

            with summary_col1:
                st.metric("Optimized Cost", format_currency(total_optimized_cost))

            with summary_col2:
                if best_row:
                    st.metric(
                        "Best Single Platform",
                        f"{best_row['Platform']}",
                        format_currency(best_row["Subtotal"]),
                    )
                else:
                    st.metric("Best Single Platform", "N/A")

            with summary_col3:
                if best_row:
                    savings = best_row["Subtotal"] - total_optimized_cost
                    st.metric("Savings", format_currency(max(savings, 0)))
                else:
                    st.metric("Savings", format_currency(0))

            if recommended_row:
                st.success(
                    f"⭐ Recommended ({recommendation_mode}): "
                    f"{recommended_row['Platform']} | {format_currency(recommended_row['Final Payable'])} | {recommended_row['Delivery']}"
                )

            if best_row:
                savings = best_row["Subtotal"] - total_optimized_cost
                st.info(
                    f"💰 Optimized basket saves {format_currency(max(savings, 0))} "
                    f"vs the cheapest single-platform subtotal."
                )
            else:
                st.warning("⚠️ No single platform has all requested products.")

            st.subheader("🛍️ Item Price Details")
            item_df = pd.DataFrame(matched_items)[
                [
                    "Platform",
                    "Requested Product",
                    "Matched Product",
                    "Unit Price",
                    "Quantity",
                    "Item Total",
                    "Delivery",
                ]
            ]
            item_df = item_df.sort_values(
                by=["Platform", "Requested Product"]
            ).reset_index(drop=True)
            item_df["Unit Price"] = item_df["Unit Price"].apply(format_currency)
            item_df["Item Total"] = item_df["Item Total"].apply(format_currency)
            st.dataframe(item_df, use_container_width=True, hide_index=True)

            if optimized_split_items:
                st.subheader("🚚 Split Basket Summary")
                split_col1, split_col2, split_col3, split_col4 = st.columns(4)
                split_col1.metric("Subtotal", format_currency(optimized_split_summary["Subtotal"]))
                split_col2.metric("Delivery Fee", format_currency(optimized_split_summary["Delivery Fee"]))
                split_col3.metric("Discount", format_currency(optimized_split_summary["Discount"]))
                split_col4.metric("Final Payable", format_currency(optimized_split_summary["Final Payable"]))
        else:
            st.warning("🔍 No products found.")
