import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
import sys
from langdetect import detect
from googletrans import Translator

# =============== SETTINGS =============== #
DATA_FILE = 'masoutis_brochure_final_dataset.csv'
SAMPLE_SIZE = 10000  # Adjust sample size if full is too big for quick visualizations
PLOTS_DIR = 'plots_masoutis'
os.makedirs(PLOTS_DIR, exist_ok=True)

# =============== HELPER FUNCTIONS =============== #

def read_csv_safe(filename):
    """Reads CSV and tries utf-8, then iso-8859-7 encodings, returns DataFrame."""
    encodings = ['utf-8', 'utf-16', 'iso-8859-7', 'windows-1253', 'latin-1']
    for enc in encodings:
        try:
            print(f"Trying encoding: {enc}")
            df = pd.read_csv(filename, encoding=enc, nrows=SAMPLE_SIZE)
            print(f"Success with encoding: {enc}")
            return df
        except Exception as e:
            print(f"Failed encoding {enc}: {e}")
    print("Could not read file with tested encodings.")
    sys.exit(1)

def detect_and_translate(text_list):
    """Detects if any string is Greek and translates to English."""
    translator = Translator()
    translated = []
    for text in text_list:
        if pd.isnull(text):
            translated.append(text)
            continue
        try:
            # Detect language of text
            if detect(str(text)) == 'el':
                translated.append(translator.translate(str(text), src='el', dest='en').text)
            else:
                translated.append(text)
        except Exception:
            translated.append(text)
    return translated

def translate_headers(df):
    """Auto-translates column names if in Greek."""
    col_translations = detect_and_translate(list(df.columns))
    df.columns = col_translations
    return df

def translate_category_values(df, cat_cols):
    """Auto-translates most frequent values in categorical columns if in Greek."""
    for col in cat_cols:
        try:
            top_vals = df[col].dropna().unique()[:10]
            translated = detect_and_translate(top_vals)
            mapping = dict(zip(top_vals, translated))
            df[col] = df[col].map(lambda x: mapping.get(x, x))
        except Exception:
            continue
    return df

# =============== DATA LOADING =============== #

print("Loading the data...")
df = read_csv_safe(DATA_FILE)

print("Translating headers if needed...")
df = translate_headers(df)

# =============== DATA OVERVIEW =============== #

print("\nDATASET OVERVIEW")
print("="*20)
print(df.info())
print(df.describe(include='all'))
print("\nSample rows:\n", df.head())

# Determine categorical and numerical columns
cat_cols = df.select_dtypes(include=['object']).columns.tolist()
num_cols = df.select_dtypes(include=['int64', 'float64']).columns.tolist()

# Try to translate frequent values/codes in categorical columns if needed
print("Translating categorical values where needed...")
df = translate_category_values(df, cat_cols)

# =============== VISUALIZATION =============== #

sns.set(style='whitegrid')

## 1. Distribution of Top Categorical Columns
for col in cat_cols:
    plt.figure(figsize=(8, 4))
    top_vals = df[col].value_counts().head(10)
    sns.barplot(x=top_vals.values, y=top_vals.index, palette='viridis')
    plt.xlabel("Count")
    plt.ylabel(col)
    plt.title(f"Top 10 Values in {col}")
    plt.tight_layout()
    plt.savefig(f"{PLOTS_DIR}/{col}_bar.png")
    plt.close()
    print(f"Plot: Top 10 {col} saved as {PLOTS_DIR}/{col}_bar.png")
    print(f"Insight: Shows the most frequent categories for '{col}' and their occurrence counts.")

## 2. Distribution of Numerical Columns
for col in num_cols:
    plt.figure(figsize=(8, 4))
    sns.histplot(df[col].dropna(), bins=20, color='royalblue', kde=True)
    plt.xlabel(col)
    plt.ylabel("Frequency")
    plt.title(f"Histogram of {col}")
    plt.tight_layout()
    plt.savefig(f"{PLOTS_DIR}/{col}_hist.png")
    plt.close()
    print(f"Plot: {col} histogram saved as {PLOTS_DIR}/{col}_hist.png")
    print(f"Insight: Shows the data spread and outliers for numeric measurements in '{col}'.")

## 3. Correlation Heatmap (for numeric columns)
if len(num_cols) > 1:
    plt.figure(figsize=(max(8, len(num_cols)), 6))
    corr = df[num_cols].corr()
    sns.heatmap(corr, annot=True, fmt=".2f", cmap='coolwarm', center=0)
    plt.title("Correlation Heatmap of Numeric Fields")
    plt.tight_layout()
    plt.savefig(f"{PLOTS_DIR}/correlation_heatmap.png")
    plt.close()
    print("Plot: correlation_heatmap.png")
    print("Insight: Reveals linear relationships between numeric fields for further analysis.")

print("\nALL plots are saved in the:", PLOTS_DIR, "directory. Review each plot with the provided insight lines.")
print("This script automatically reads Greek text and translates where possible for easier analysis.")

# =============== EXPLANATIONS =============== #
print("""
Script Explanations:
1. The script reads the CSV, accounting for encoding differences (Greek/English).
2. Column headers (and category values) are translated to English if detected in Greek, enabling clear plot labels and readability.
3. Bar charts are created for top categorical features to visualize dominant brands, categories, or other text fields.
4. Histograms are created for each numeric column to show distribution and outliers of prices, quantities, or numeric fields.
5. A correlation heatmap highlights pairwise correlations between numeric variables, showing possible dependencies in pricing, discounting, or sizes.
6. All outputs have clear English titles, axis labels, and legends for accessibility.

Feel free to modify 'SAMPLE_SIZE' or 'PLOTS_DIR' as needed for your hardware and data volume.

Ready to use!
""")
