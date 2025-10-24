# Let me create a comprehensive sentiment analysis and preference scraping solution
# Using the corrected Masoutis brochure dataset

import pandas as pd

# Load the final dataset
df = pd.read_csv('masoutis_brochure_final_dataset.csv')

print("=== CREATING SENTIMENT ANALYSIS & PREFERENCE SCRAPING SOLUTION ===")
print(f"Dataset loaded: {len(df)} products")

# Create a comprehensive solution structure
solution_structure = {
    "Phase 1": "Data Preparation & Product Matching",
    "Phase 2": "Multi-Platform Scraping Setup", 
    "Phase 3": "Sentiment Analysis Implementation",
    "Phase 4": "Data Integration & Visualization"
}

print("\nSOLUTION PHASES:")
for phase, desc in solution_structure.items():
    print(f"{phase}: {desc}")

# Analyze the products for scraping strategy
print(f"\n=== DATASET ANALYSIS FOR SCRAPING ===")
print(f"Unique brands: {df['brand_english'].nunique()}")
print(f"Unique categories: {df['category'].nunique()}")
print(f"Products with international brands: {len(df[df['brand_reputation'] == 'Premium International Brand'])}")

# Create searchable terms for each product
df['search_terms'] = df.apply(lambda row: [
    row['brand_english'],
    row['product_name_english'], 
    row['searchable_name'],
    f"{row['brand_english']} {row['category']}"
], axis=1)

print(f"\nSample search terms generated:")
for i in range(3):
    product = df.iloc[i]
    print(f"Product: {product['brand_english']} {product['product_name_english']}")
    print(f"Search terms: {product['search_terms']}")
    print()