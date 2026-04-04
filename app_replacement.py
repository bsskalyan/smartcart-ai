import pandas as pd
import streamlit as st

from utils.comparator import compare_product_list


st.title("SmartCart AI")

pincode = st.text_input("Enter Pincode")
products_input = st.text_input("Enter Products (comma-separated)")

if st.button("Search"):
    products = [product.strip() for product in products_input.split(",") if product.strip()]

    if not products:
        st.warning("Please enter at least one product")
    else:
        itemized_results, totals = compare_product_list(products)

        if itemized_results:
            st.subheader("Matched Products")
            st.table(pd.DataFrame(itemized_results))

            st.subheader("Total Price Per Platform")
            st.table(pd.DataFrame(totals))

            complete_totals = [row for row in totals if row["Missing Products"] == "-"]

            if complete_totals:
                best = min(complete_totals, key=lambda row: row["Total Price"])
                st.success(f"Best complete option: {best['Platform']} at Rs {best['Total Price']}")
            else:
                st.warning("No single platform has all requested products")
        else:
            st.warning("No products found")
