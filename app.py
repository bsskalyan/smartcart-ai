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


def format_currency(value):
    return f"Rs {value}"


def render_platform_card(title, platform, amount, delivery, kind):
    with st.container(border=True):
        st.markdown(f"### {title}")
        st.metric(platform, format_currency(amount), delivery)
        if kind == "recommended":
            st.caption("Balanced using your selected recommendation mode")
        elif kind == "cheapest":
            st.caption("Lowest final payable among complete carts")
        else:
            st.caption("Split the basket across platforms for the lowest total")


st.set_page_config(page_title="SmartCart AI", page_icon="🛒", layout="wide")

st.title("🛒 SmartCart AI")
st.caption("Compare basket prices, delivery speed, and best-value shopping plans across platforms.")

with st.container(border=True):
    st.markdown("### 🧾 Basket Input")
    input_col1, input_col2, input_col3 = st.columns([1.1, 1.8, 1.1])

    with input_col1:
        pincode = st.text_input("Pincode")

    with input_col2:
        products_input = st.text_input(
            "Products with Quantity",
            placeholder="milk:2, bread:1",
        )

    with input_col3:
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
        optimized_items, optimized_summary = optimize_split_basket(product_requests)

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

            st.markdown("## ✨ Highlights")
            summary_col1, summary_col2, summary_col3 = st.columns(3)

            with summary_col1:
                if recommended_row:
                    render_platform_card(
                        f"⭐ Recommended ({recommendation_mode})",
                        recommended_row["Platform"],
                        recommended_row["Final Payable"],
                        recommended_row["Delivery"],
                        "recommended",
                    )

            with summary_col2:
                if best_row:
                    render_platform_card(
                        "💰 Cheapest Complete Cart",
                        best_row["Platform"],
                        best_row["Final Payable"],
                        best_row["Delivery"],
                        "cheapest",
                    )

            with summary_col3:
                if optimized_items:
                    platforms_used = ", ".join(sorted({item["Platform"] for item in optimized_items}))
                    render_platform_card(
                        "🧠 Optimized Basket Plan",
                        platforms_used,
                        optimized_summary["Final Payable"],
                        "Split order",
                        "optimized",
                    )

            quick_col1, quick_col2, quick_col3 = st.columns(3)
            highest_complete_total = max(
                [row["Final Payable"] for row in totals if row["Items Found"] == len(product_requests)],
                default=0,
            )
            optimized_savings = 0
            if best_row and optimized_items:
                optimized_savings = best_row["Final Payable"] - optimized_summary["Final Payable"]

            with quick_col1:
                st.metric("📦 Products Requested", len(product_requests))
            with quick_col2:
                st.metric("🏷️ Highest Complete Cart", format_currency(highest_complete_total))
            with quick_col3:
                st.metric("🎉 Split-Order Savings", format_currency(max(optimized_savings, 0)))

            st.markdown("## 🛍️ Item Price Details")
            item_df = pd.DataFrame(matched_items)[
                ["Platform", "Requested Product", "Matched Product", "Unit Price", "Quantity", "Item Total", "Delivery"]
            ]
            item_df = item_df.sort_values(by=["Platform", "Requested Product"]).reset_index(drop=True)
            item_df["Unit Price"] = item_df["Unit Price"].apply(format_currency)
            item_df["Item Total"] = item_df["Item Total"].apply(format_currency)
            st.dataframe(item_df, use_container_width=True, hide_index=True)

            st.markdown("## 📊 Platform Comparison")
            comparison_df = pd.DataFrame(totals)[
                ["Platform", "Subtotal", "Delivery Fee", "Discount", "Final Payable", "Items Found", "Delivery", "Best", "Recommended", "Savings"]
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

            if optimized_items:
                st.markdown("## 🧠 Optimized Basket Plan")
                optimized_df = pd.DataFrame(optimized_items)[
                    ["Requested Product", "Matched Product", "Platform", "Unit Price", "Quantity", "Item Total", "Delivery"]
                ]
                optimized_df = optimized_df.sort_values(by=["Requested Product"]).reset_index(drop=True)
                optimized_df["Unit Price"] = optimized_df["Unit Price"].apply(format_currency)
                optimized_df["Item Total"] = optimized_df["Item Total"].apply(format_currency)
                st.dataframe(optimized_df, use_container_width=True, hide_index=True)

                fee_col1, fee_col2, fee_col3, fee_col4 = st.columns(4)
                fee_col1.metric("Subtotal", format_currency(optimized_summary["Subtotal"]))
                fee_col2.metric("Delivery Fee", format_currency(optimized_summary["Delivery Fee"]))
                fee_col3.metric("Discount", format_currency(optimized_summary["Discount"]))
                fee_col4.metric("Final Payable", format_currency(optimized_summary["Final Payable"]))

            if best_row:
                st.success(
                    f"✅ Best complete cart: {best_row['Platform']} at {format_currency(best_row['Final Payable'])}. "
                    f"You save {format_currency(best_row['Savings'])} compared to the highest complete cart."
                )
            else:
                st.warning("⚠️ No single platform has all requested products.")
        else:
            st.warning("🔍 No products found.")
