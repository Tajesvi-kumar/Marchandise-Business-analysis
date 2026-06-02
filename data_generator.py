import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

random.seed()
np.random.seed()

PRODUCTS = {
    "BF1543": "Clothing", "BF1545": "Other",  "BF1546": "Clothing",
    "BF1547": "Ornaments","BF1548": "Clothing","BF1549": "Clothing",
    "BF1550": "Clothing", "BF1551": "Ornaments","BF1552": "Ornaments",
    "BF1553": "Ornaments","BF1554": "Other",   "BF1555": "Other",
    "BF1544": "Other",
}

PRODUCT_PRICES = {
    "BF1543": 100, "BF1545": 10,  "BF1546": 85,
    "BF1547": 32,  "BF1548": 65,  "BF1549": 75,
    "BF1550": 90,  "BF1551": 28,  "BF1552": 45,
    "BF1553": 20,  "BF1554": 22,  "BF1555": 8,
    "BF1544": 9,
}

COUNTRIES = {
    "USA": ["New York","Los Angeles","Chicago","Houston","San Francisco","Austin","Sacramento","San Antonio"],
    "UK":  ["London","Manchester","Birmingham","Leeds"],
    "India": ["Mumbai","Delhi","Bangalore","Chennai"],
    "Canada": ["Toronto","Vancouver","Montreal"],
    "Australia": ["Sydney","Melbourne","Brisbane"],
    "Ireland": ["Dublin","Cork"],
    "France": ["Paris","Lyon"],
}

REVIEW_MAP = {
    5: ["Excellent"],
    4: ["Good"],
    3: ["Neutral"],
    2: ["Poor"],
    1: ["Terrible"],
}

REVIEW_TEXTS = {
    "Excellent": [
        "Exquisite craftsmanship here is absolutely appreciated.",
        "Great design is one of the major positives of this product.",
        "Incredible detailing was clearly evident.",
        "Premium quality as usual.",
        "The product had excellent quality.",
    ],
    "Good": [
        "Discount deals was greatly appreciated.",
        "Good value for money.",
        "Satisfied with the purchase.",
        "Would recommend to others.",
    ],
    "Neutral": ["It was okay.", "Average product.", "Nothing special."],
    "Poor": ["Not happy with the quality.", "Expected better.", "Disappointing."],
    "Terrible": ["Very poor quality.", "Would not buy again.", "Waste of money."],
}

BUYER_CATEGORIES = ["Occasional Buyer (6-10)", "Repeat Buyer (2-5)", "Frequent Buyer (11-20)", "One-Time Buyer", "Very Frequent Buyer (20+)"]


def generate_orders():
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365)
    
    rows  = []
    order_id = random.randint(100000, 200000)

    current_date = start_date
    while current_date <= end_date:
        if current_date.date() == end_date.date():
            hours_passed = end_date.hour + (end_date.minute / 60.0)
            n_orders = max(1, int(random.uniform(0.5, 1.5) * hours_passed))
        else:
            n_orders = random.randint(15, 30)

        for _ in range(n_orders):
            if current_date.date() == end_date.date():
                if end_date.hour > 0:
                    order_time = current_date.replace(hour=random.randint(0, end_date.hour), minute=random.randint(0, 59))
                else:
                    order_time = current_date.replace(hour=0, minute=random.randint(0, end_date.minute))
                if order_time > end_date:
                    order_time = end_date
            else:
                order_time = current_date.replace(hour=random.randint(0, 23), minute=random.randint(0, 59))
                
            product_id = random.choice(list(PRODUCTS.keys()))
            category   = PRODUCTS[product_id]
            qty        = random.randint(1, 5)
            unit_price = PRODUCT_PRICES[product_id]
            total_sales = round(unit_price * qty * random.uniform(0.9, 1.3), 2)
            rating     = random.choices([1,2,3,4,5], weights=[5,8,15,40,32])[0]
            review_cat = REVIEW_MAP[rating][0]
            review_txt = random.choice(REVIEW_TEXTS[review_cat])
            age        = random.randint(18, 35)
            country    = random.choices(
                list(COUNTRIES.keys()),
                weights=[468, 177, 70, 71, 34, 36, 34]
            )[0]
            city       = random.choice(COUNTRIES[country])
            shipping   = round(random.uniform(5, 30), 2)
            tax_rate   = 0.15
            tax        = round(total_sales * tax_rate, 2)
            expense    = round(total_sales * random.uniform(0.45, 0.55), 2)
            net_profit = round(total_sales - expense - tax - shipping, 2)
            domestic   = "Domestic" if country == "USA" else "International"
            gender     = random.choice(["Male", "Female"])
            buyer_cat  = random.choices(BUYER_CATEGORIES, weights=[304,304,228,33,21])[0]

            rows.append({
                "Order Date":       order_time,
                "Order ID":         order_id,
                "Product Category": category,
                "Product ID":       product_id,
                "Qty":              qty,
                "Rating":           rating,
                "Review Category":  review_cat,
                "Review":           review_txt,
                "Total Sales":      total_sales,
                "Tax":              tax,
                "Shipping Charges": shipping,
                "Expense":          expense,
                "Net Profit":       net_profit,
                "Age":              age,
                "Country":          country,
                "City":             city,
                "Shipping Type":    domestic,
                "Gender":           gender,
                "Buyer Category":   buyer_cat,
            })
            order_id += random.randint(1, 10)
            
        current_date += timedelta(days=1)

    df = pd.DataFrame(rows)
    df["Year"]  = df["Order Date"].dt.year
    df["Month"] = df["Order Date"].dt.month
    df["Month Name"] = df["Order Date"].dt.strftime("%B")
    df["Age Group"] = pd.cut(df["Age"], bins=[17,22,27,32,35],
                              labels=["18-22","23-27","28-32","33-35"])
    return df


def get_data():
    return generate_orders()


def generate_new_orders(num_orders=1):
    rows = []
    order_id = random.randint(300000, 400000)
    current_time = datetime.now()
    
    for _ in range(num_orders):
        product_id = random.choice(list(PRODUCTS.keys()))
        category   = PRODUCTS[product_id]
        qty        = random.randint(1, 5)
        unit_price = PRODUCT_PRICES[product_id]
        total_sales = round(unit_price * qty * random.uniform(0.9, 1.3), 2)
        rating     = random.choices([1,2,3,4,5], weights=[5,8,15,40,32])[0]
        review_cat = REVIEW_MAP[rating][0]
        review_txt = random.choice(REVIEW_TEXTS[review_cat])
        age        = random.randint(18, 35)
        country    = random.choices(
            list(COUNTRIES.keys()),
            weights=[468, 177, 70, 71, 34, 36, 34]
        )[0]
        city       = random.choice(COUNTRIES[country])
        shipping   = round(random.uniform(5, 30), 2)
        tax_rate   = 0.15
        tax        = round(total_sales * tax_rate, 2)
        expense    = round(total_sales * random.uniform(0.45, 0.55), 2)
        net_profit = round(total_sales - expense - tax - shipping, 2)
        domestic   = "Domestic" if country == "USA" else "International"
        gender     = random.choice(["Male", "Female"])
        buyer_cat  = random.choices(BUYER_CATEGORIES, weights=[304,304,228,33,21])[0]

        rows.append({
            "Order Date":       current_time,
            "Order ID":         order_id,
            "Product Category": category,
            "Product ID":       product_id,
            "Qty":              qty,
            "Rating":           rating,
            "Review Category":  review_cat,
            "Review":           review_txt,
            "Total Sales":      total_sales,
            "Tax":              tax,
            "Shipping Charges": shipping,
            "Expense":          expense,
            "Net Profit":       net_profit,
            "Age":              age,
            "Country":          country,
            "City":             city,
            "Shipping Type":    domestic,
            "Gender":           gender,
            "Buyer Category":   buyer_cat,
        })
        order_id += random.randint(1, 10)
    
    df = pd.DataFrame(rows)
    df["Year"]  = df["Order Date"].dt.year
    df["Month"] = df["Order Date"].dt.month
    df["Month Name"] = df["Order Date"].dt.strftime("%B")
    df["Age Group"] = pd.cut(df["Age"], bins=[17,22,27,32,35],
                              labels=["18-22","23-27","28-32","33-35"])
    return df
