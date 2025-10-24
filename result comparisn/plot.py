import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Load a sample of the data (adjust nrows if dataset is very large)
df = pd.read_csv('sentiment_analysis.csv', nrows=10000)

# Display basic info
print("Columns:", df.columns.tolist())
print("\nData Types:")
print(df.dtypes)
print("\nSample Rows:")
print(df.head())

# Make directory for plots if necessary
import os
os.makedirs("plots", exist_ok=True)

# Plot value counts for categorical columns
cat_cols = ['brand', 'category']
for col in cat_cols:
    plt.figure(figsize=(8,4))
    sns.countplot(y=col, data=df, order=df[col].value_counts().index[:10])
    plt.title(f"Top values in '{col}'")
    plt.tight_layout()
    plt.savefig(f"plots/{col}_count.png")
    plt.close()

# Histograms for numeric columns
num_cols = df.select_dtypes(include=['float64','int64']).columns
for col in num_cols:
    plt.figure(figsize=(8,4))
    sns.histplot(df[col].dropna(), kde=True, bins=20)
    plt.title(f"Distribution: {col}")
    plt.tight_layout()
    plt.savefig(f"plots/{col}_hist.png")
    plt.close()

# For sentiment_summary or ratio columns (if they exist and are numeric)
ratio_cols = [c for c in df.columns if 'ratio' in c]
for col in ratio_cols:
    plt.figure(figsize=(8,4))
    sns.histplot(df[col].dropna(), kde=True, bins=20)
    plt.title(f"Distribution: {col}")
    plt.tight_layout()
    plt.savefig(f"plots/{col}_hist.png")
    plt.close()

# Show the first few examples of a text field to understand the content
if 'sentiment_summary' in df.columns:
    print("\nSample Sentiment Summary:")
    print(df['sentiment_summary'].head())

# Print instructions
print("Plots saved into 'plots/' directory. Review them for column-wise insights.")
