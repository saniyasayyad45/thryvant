
# THRYVANT Dataset

## Source
Olist Brazilian E-Commerce Public Dataset

Source: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

## Contents
The dataset includes:
- Customers
- Orders
- Order items
- Payments
- Reviews
- Products
- Sellers
- Geolocation
- Product category translations

## Usage
Raw CSV files are stored locally in `data/raw/archive/`.
They are excluded from Git tracking.

## Notes
- Historical Brazilian e-commerce data (2016–2018).
- Use customer_unique_id to identify repeat customers.
- Avoid directly joining order items and payments before aggregating, as this can inflate revenue.
- Review order statuses and timestamps before calculating business KPIs.

Dataset attribution and licence terms should be checked on the original Kaggle source.
