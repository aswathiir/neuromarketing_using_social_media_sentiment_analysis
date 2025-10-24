#!/usr/bin/env python3
"""
Comprehensive Visualization Generator for Masoutis Sentiment Analysis
- Page-by-page analysis (6 pages)
- Overall analysis
- Category-wise analysis
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import ast
from matplotlib.patches import Rectangle
import numpy as np
import warnings
warnings.filterwarnings('ignore')

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (20, 12)
plt.rcParams['font.size'] = 10

def load_and_merge_data():
    """Load and merge sentiment analysis with original dataset"""
    print("📂 Loading datasets...")
    
    # Load sentiment analysis results
    sentiment_df = pd.read_csv('sentiment_analysis.csv')
    
    # Load original dataset with page numbers
    original_df = pd.read_csv('masoutis_brochure_final_dataset.csv')
    
    # Merge on searchable_name
    merged_df = sentiment_df.merge(
        original_df[['searchable_name', 'page', 'grid_row', 'grid_col', 'brand_english', 'product_name_english']],
        left_on='product_name',
        right_on='searchable_name',
        how='left'
    )
    
    print(f"✅ Loaded {len(merged_df)} products with page information")
    print(f"   Pages: {sorted(merged_df['page'].dropna().unique())}")
    print(f"   Categories: {merged_df['category'].nunique()}")
    
    return merged_df

def create_page_visualization(df, page_num, output_prefix='page'):
    """Create comprehensive visualization for a single page"""
    page_data = df[df['page'] == page_num].copy()
    
    if len(page_data) == 0:
        print(f"⚠️  No data for page {page_num}")
        return
    
    print(f"📊 Creating visualization for Page {page_num} ({len(page_data)} products)...")
    
    # Create figure with 8 subplots
    fig = plt.figure(figsize=(20, 12))
    fig.suptitle(f'Masoutis Product Sentiment Analysis - Page {page_num}', 
                 fontsize=20, fontweight='bold', y=0.995)
    
    # 1. Sentiment Distribution Pie Chart
    ax1 = plt.subplot(3, 3, 1)
    sentiment_counts = page_data['positive_ratio'].apply(
        lambda x: 'Positive' if x > 0.5 else 'Negative' if x < 0.3 else 'Neutral'
    ).value_counts()
    
    colors = {'Positive': '#4CAF50', 'Neutral': '#FFC107', 'Negative': '#F44336'}
    pie_colors = [colors.get(label, '#999') for label in sentiment_counts.index]
    
    ax1.pie(sentiment_counts.values, labels=sentiment_counts.index, autopct='%1.1f%%',
            colors=pie_colors, startangle=90)
    ax1.set_title(f'Sentiment Distribution\n({len(page_data)} products)', fontweight='bold')
    
    # 2. Positive vs Negative Ratio
    ax2 = plt.subplot(3, 3, 2)
    avg_positive = page_data['positive_ratio'].mean()
    avg_negative = page_data['negative_ratio'].mean()
    avg_neutral = 1 - avg_positive - avg_negative
    
    bars = ax2.bar(['Positive', 'Neutral', 'Negative'], 
                   [avg_positive, avg_neutral, avg_negative],
                   color=['#4CAF50', '#FFC107', '#F44336'])
    ax2.set_ylabel('Average Ratio')
    ax2.set_title('Average Sentiment Ratios', fontweight='bold')
    ax2.set_ylim(0, 1)
    
    # Add value labels on bars
    for bar in bars:
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.1%}', ha='center', va='bottom', fontweight='bold')
    
    # 3. Top Products by Mentions
    ax3 = plt.subplot(3, 3, 3)
    top_products = page_data.nlargest(5, 'total_mentions')[['brand', 'total_mentions']].copy()
    
    if len(top_products) > 0:
        top_products['label'] = top_products['brand'].str[:15]
        bars = ax3.barh(range(len(top_products)), top_products['total_mentions'].values)
        ax3.set_yticks(range(len(top_products)))
        ax3.set_yticklabels(top_products['label'].values)
        ax3.set_xlabel('Mentions')
        ax3.set_title('Top 5 Products by Mentions', fontweight='bold')
        ax3.invert_yaxis()
        
        # Color bars by sentiment
        for i, (idx, row) in enumerate(top_products.iterrows()):
            product_row = page_data[page_data['brand'] == row['brand']].iloc[0]
            if product_row['positive_ratio'] > 0.5:
                bars[i].set_color('#4CAF50')
            elif product_row['positive_ratio'] < 0.3:
                bars[i].set_color('#F44336')
            else:
                bars[i].set_color('#FFC107')
    
    # 4. Sentiment by Category
    ax4 = plt.subplot(3, 3, 4)
    category_sentiment = page_data.groupby('category').agg({
        'positive_ratio': 'mean',
        'product_name': 'count'
    }).reset_index()
    category_sentiment.columns = ['category', 'avg_positive', 'count']
    category_sentiment = category_sentiment.sort_values('avg_positive', ascending=False)
    
    if len(category_sentiment) > 0:
        bars = ax4.barh(range(len(category_sentiment)), category_sentiment['avg_positive'].values)
        ax4.set_yticks(range(len(category_sentiment)))
        ax4.set_yticklabels([f"{cat} (n={cnt})" for cat, cnt in 
                             zip(category_sentiment['category'].values, 
                                 category_sentiment['count'].values)])
        ax4.set_xlabel('Average Positive Ratio')
        ax4.set_title('Sentiment by Category', fontweight='bold')
        ax4.set_xlim(0, 1)
        ax4.invert_yaxis()
        
        # Color bars
        for i, val in enumerate(category_sentiment['avg_positive'].values):
            if val > 0.5:
                bars[i].set_color('#4CAF50')
            elif val < 0.3:
                bars[i].set_color('#F44336')
            else:
                bars[i].set_color('#FFC107')
    
    # 5. Price vs Sentiment Correlation
    ax5 = plt.subplot(3, 3, 5)
    price_data = page_data[page_data['price'].notna()].copy()
    
    if len(price_data) > 0:
        scatter = ax5.scatter(price_data['price'], price_data['positive_ratio'],
                            s=price_data['total_mentions']*10, alpha=0.6,
                            c=price_data['positive_ratio'], cmap='RdYlGn', vmin=0, vmax=1)
        ax5.set_xlabel('Price (€)')
        ax5.set_ylabel('Positive Ratio')
        ax5.set_title('Price vs Sentiment\n(size = mentions)', fontweight='bold')
        plt.colorbar(scatter, ax=ax5, label='Positive Ratio')
        
        # Add trend line
        if len(price_data) > 1:
            z = np.polyfit(price_data['price'], price_data['positive_ratio'], 1)
            p = np.poly1d(z)
            ax5.plot(price_data['price'], p(price_data['price']), 
                    "r--", alpha=0.8, linewidth=2)
    
    # 6. Data Sources Breakdown
    ax6 = plt.subplot(3, 3, 6)
    
    # Parse source_breakdown column
    all_sources = {}
    for sources_str in page_data['source_breakdown'].dropna():
        try:
            sources_dict = ast.literal_eval(sources_str)
            for source, count in sources_dict.items():
                all_sources[source] = all_sources.get(source, 0) + count
        except:
            pass
    
    if all_sources:
        sources_df = pd.DataFrame(list(all_sources.items()), 
                                 columns=['Source', 'Mentions'])
        sources_df = sources_df.sort_values('Mentions', ascending=True)
        
        ax6.barh(sources_df['Source'], sources_df['Mentions'], color='#2196F3')
        ax6.set_xlabel('Total Mentions')
        ax6.set_title('Data Sources', fontweight='bold')
    
    # 7. Mentions Distribution
    ax7 = plt.subplot(3, 3, 7)
    ax7.hist(page_data['total_mentions'], bins=15, color='#9C27B0', alpha=0.7, edgecolor='black')
    ax7.set_xlabel('Mentions per Product')
    ax7.set_ylabel('Frequency')
    ax7.set_title('Distribution of Mentions', fontweight='bold')
    ax7.axvline(page_data['total_mentions'].mean(), color='red', 
                linestyle='--', linewidth=2, label=f"Mean: {page_data['total_mentions'].mean():.1f}")
    ax7.legend()
    
    # 8. Grid Position Heatmap (if grid data available)
    ax8 = plt.subplot(3, 3, 8)
    
    if 'grid_row' in page_data.columns and 'grid_col' in page_data.columns:
        grid_data = page_data[page_data['grid_row'].notna() & page_data['grid_col'].notna()].copy()
        
        if len(grid_data) > 0:
            # Create heatmap matrix
            max_row = int(grid_data['grid_row'].max())
            max_col = int(grid_data['grid_col'].max())
            heatmap_matrix = np.zeros((max_row, max_col))
            
            for _, row in grid_data.iterrows():
                r = int(row['grid_row']) - 1
                c = int(row['grid_col']) - 1
                if 0 <= r < max_row and 0 <= c < max_col:
                    heatmap_matrix[r, c] = row['positive_ratio']
            
            im = ax8.imshow(heatmap_matrix, cmap='RdYlGn', aspect='auto', vmin=0, vmax=1)
            ax8.set_xlabel('Column')
            ax8.set_ylabel('Row')
            ax8.set_title('Product Grid Layout\n(color = sentiment)', fontweight='bold')
            plt.colorbar(im, ax=ax8, label='Positive Ratio')
    
    # 9. Summary Statistics Table
    ax9 = plt.subplot(3, 3, 9)
    ax9.axis('off')
    
    stats_text = f"""
    📊 SUMMARY STATISTICS
    
    Total Products: {len(page_data)}
    Total Mentions: {page_data['total_mentions'].sum():.0f}
    
    Avg Mentions/Product: {page_data['total_mentions'].mean():.1f}
    
    Sentiment Breakdown:
    • Positive: {(page_data['positive_ratio'] > 0.5).sum()} products ({(page_data['positive_ratio'] > 0.5).sum()/len(page_data)*100:.1f}%)
    • Neutral: {((page_data['positive_ratio'] >= 0.3) & (page_data['positive_ratio'] <= 0.5)).sum()} products
    • Negative: {(page_data['positive_ratio'] < 0.3).sum()} products ({(page_data['positive_ratio'] < 0.3).sum()/len(page_data)*100:.1f}%)
    
    Avg Positive Ratio: {page_data['positive_ratio'].mean():.1%}
    Avg Negative Ratio: {page_data['negative_ratio'].mean():.1%}
    
    Price Range: €{page_data['price'].min():.2f} - €{page_data['price'].max():.2f}
    Avg Price: €{page_data['price'].mean():.2f}
    """
    
    ax9.text(0.1, 0.5, stats_text, fontsize=11, verticalalignment='center',
             family='monospace', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.3))
    
    plt.tight_layout()
    
    # Save figure
    filename = f'{output_prefix}_{page_num}_analysis.png'
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"✅ Saved: {filename}")
    plt.close()

def create_overall_visualization(df, output_filename='overall_analysis.png'):
    """Create comprehensive visualization for all products"""
    print(f"\n📊 Creating overall visualization ({len(df)} products)...")
    
    # Create figure with 8 subplots
    fig = plt.figure(figsize=(20, 12))
    fig.suptitle(f'Masoutis Product Sentiment Analysis - Complete Dataset ({len(df)} products)', 
                 fontsize=20, fontweight='bold', y=0.995)
    
    # 1. Overall Sentiment Distribution
    ax1 = plt.subplot(3, 3, 1)
    sentiment_counts = df['positive_ratio'].apply(
        lambda x: 'Positive' if x > 0.5 else 'Negative' if x < 0.3 else 'Neutral'
    ).value_counts()
    
    colors = {'Positive': '#4CAF50', 'Neutral': '#FFC107', 'Negative': '#F44336'}
    pie_colors = [colors.get(label, '#999') for label in sentiment_counts.index]
    
    ax1.pie(sentiment_counts.values, labels=sentiment_counts.index, autopct='%1.1f%%',
            colors=pie_colors, startangle=90)
    ax1.set_title('Overall Sentiment Distribution', fontweight='bold')
    
    # 2. Sentiment by Page
    ax2 = plt.subplot(3, 3, 2)
    page_sentiment = df.groupby('page')['positive_ratio'].mean().sort_index()
    
    bars = ax2.bar(page_sentiment.index, page_sentiment.values)
    ax2.set_xlabel('Page Number')
    ax2.set_ylabel('Average Positive Ratio')
    ax2.set_title('Sentiment by Page', fontweight='bold')
    ax2.set_ylim(0, 1)
    
    for i, (page, val) in enumerate(page_sentiment.items()):
        if val > 0.5:
            bars[i].set_color('#4CAF50')
        elif val < 0.3:
            bars[i].set_color('#F44336')
        else:
            bars[i].set_color('#FFC107')
        ax2.text(page, val, f'{val:.2f}', ha='center', va='bottom', fontweight='bold')
    
    # 3. Top 10 Products by Mentions
    ax3 = plt.subplot(3, 3, 3)
    top_products = df.nlargest(10, 'total_mentions')[['brand', 'total_mentions', 'positive_ratio']].copy()
    top_products['label'] = top_products['brand'].str[:20]
    
    bars = ax3.barh(range(len(top_products)), top_products['total_mentions'].values)
    ax3.set_yticks(range(len(top_products)))
    ax3.set_yticklabels(top_products['label'].values, fontsize=9)
    ax3.set_xlabel('Mentions')
    ax3.set_title('Top 10 Products by Mentions', fontweight='bold')
    ax3.invert_yaxis()
    
    for i, ratio in enumerate(top_products['positive_ratio'].values):
        if ratio > 0.5:
            bars[i].set_color('#4CAF50')
        elif ratio < 0.3:
            bars[i].set_color('#F44336')
        else:
            bars[i].set_color('#FFC107')
    
    # 4. Sentiment by Category
    ax4 = plt.subplot(3, 3, 4)
    category_sentiment = df.groupby('category').agg({
        'positive_ratio': 'mean',
        'product_name': 'count'
    }).reset_index()
    category_sentiment.columns = ['category', 'avg_positive', 'count']
    category_sentiment = category_sentiment.sort_values('avg_positive', ascending=False).head(15)
    
    bars = ax4.barh(range(len(category_sentiment)), category_sentiment['avg_positive'].values)
    ax4.set_yticks(range(len(category_sentiment)))
    ax4.set_yticklabels([f"{cat[:15]} (n={cnt})" for cat, cnt in 
                         zip(category_sentiment['category'].values, 
                             category_sentiment['count'].values)], fontsize=8)
    ax4.set_xlabel('Average Positive Ratio')
    ax4.set_title('Top 15 Categories by Sentiment', fontweight='bold')
    ax4.set_xlim(0, 1)
    ax4.invert_yaxis()
    
    for i, val in enumerate(category_sentiment['avg_positive'].values):
        if val > 0.5:
            bars[i].set_color('#4CAF50')
        elif val < 0.3:
            bars[i].set_color('#F44336')
        else:
            bars[i].set_color('#FFC107')
    
    # 5. Price vs Sentiment
    ax5 = plt.subplot(3, 3, 5)
    price_data = df[df['price'].notna()].copy()
    
    scatter = ax5.scatter(price_data['price'], price_data['positive_ratio'],
                        s=price_data['total_mentions']*5, alpha=0.5,
                        c=price_data['positive_ratio'], cmap='RdYlGn', vmin=0, vmax=1)
    ax5.set_xlabel('Price (€)')
    ax5.set_ylabel('Positive Ratio')
    ax5.set_title('Price vs Sentiment (size = mentions)', fontweight='bold')
    plt.colorbar(scatter, ax=ax5, label='Positive Ratio')
    
    if len(price_data) > 1:
        z = np.polyfit(price_data['price'], price_data['positive_ratio'], 1)
        p = np.poly1d(z)
        ax5.plot(price_data['price'], p(price_data['price']), 
                "r--", alpha=0.8, linewidth=2, label=f'Trend: y={z[0]:.3f}x+{z[1]:.3f}')
        ax5.legend()
    
    # 6. All Data Sources
    ax6 = plt.subplot(3, 3, 6)
    all_sources = {}
    for sources_str in df['source_breakdown'].dropna():
        try:
            sources_dict = ast.literal_eval(sources_str)
            for source, count in sources_dict.items():
                all_sources[source] = all_sources.get(source, 0) + count
        except:
            pass
    
    if all_sources:
        sources_df = pd.DataFrame(list(all_sources.items()), 
                                 columns=['Source', 'Mentions'])
        sources_df = sources_df.sort_values('Mentions', ascending=True)
        
        ax6.barh(sources_df['Source'], sources_df['Mentions'], color='#2196F3')
        ax6.set_xlabel('Total Mentions')
        ax6.set_title('Data Sources Breakdown', fontweight='bold')
    
    # 7. Mentions Distribution Histogram
    ax7 = plt.subplot(3, 3, 7)
    ax7.hist(df['total_mentions'], bins=20, color='#9C27B0', alpha=0.7, edgecolor='black')
    ax7.set_xlabel('Mentions per Product')
    ax7.set_ylabel('Frequency')
    ax7.set_title('Distribution of Mentions', fontweight='bold')
    ax7.axvline(df['total_mentions'].mean(), color='red', 
                linestyle='--', linewidth=2, label=f"Mean: {df['total_mentions'].mean():.1f}")
    ax7.axvline(df['total_mentions'].median(), color='blue', 
                linestyle='--', linewidth=2, label=f"Median: {df['total_mentions'].median():.1f}")
    ax7.legend()
    
    # 8. Products per Page
    ax8 = plt.subplot(3, 3, 8)
    page_counts = df['page'].value_counts().sort_index()
    
    ax8.bar(page_counts.index, page_counts.values, color='#00BCD4', edgecolor='black')
    ax8.set_xlabel('Page Number')
    ax8.set_ylabel('Number of Products')
    ax8.set_title('Products per Page', fontweight='bold')
    
    for page, count in page_counts.items():
        ax8.text(page, count, str(count), ha='center', va='bottom', fontweight='bold')
    
    # 9. Summary Statistics
    ax9 = plt.subplot(3, 3, 9)
    ax9.axis('off')
    
    stats_text = f"""
    📊 COMPLETE DATASET SUMMARY
    
    Total Products: {len(df)}
    Total Pages: {df['page'].nunique()}
    Total Categories: {df['category'].nunique()}
    
    Total Mentions: {df['total_mentions'].sum():.0f}
    Avg Mentions/Product: {df['total_mentions'].mean():.1f}
    Median Mentions: {df['total_mentions'].median():.0f}
    
    Overall Sentiment:
    • Positive: {(df['positive_ratio'] > 0.5).sum()} ({(df['positive_ratio'] > 0.5).sum()/len(df)*100:.1f}%)
    • Neutral: {((df['positive_ratio'] >= 0.3) & (df['positive_ratio'] <= 0.5)).sum()}
    • Negative: {(df['positive_ratio'] < 0.3).sum()} ({(df['positive_ratio'] < 0.3).sum()/len(df)*100:.1f}%)
    
    Avg Positive Ratio: {df['positive_ratio'].mean():.1%}
    Avg Negative Ratio: {df['negative_ratio'].mean():.1%}
    
    Price Statistics:
    • Range: €{df['price'].min():.2f} - €{df['price'].max():.2f}
    • Average: €{df['price'].mean():.2f}
    • Median: €{df['price'].median():.2f}
    """
    
    ax9.text(0.1, 0.5, stats_text, fontsize=11, verticalalignment='center',
             family='monospace', bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.3))
    
    plt.tight_layout()
    plt.savefig(output_filename, dpi=300, bbox_inches='tight')
    print(f"✅ Saved: {output_filename}")
    plt.close()

def create_category_visualization(df, category, output_prefix='category'):
    """Create visualization for a specific category"""
    cat_data = df[df['category'] == category].copy()
    
    if len(cat_data) == 0:
        print(f"⚠️  No data for category: {category}")
        return
    
    print(f"📊 Creating visualization for category: {category} ({len(cat_data)} products)...")
    
    # Create figure
    fig = plt.figure(figsize=(20, 12))
    fig.suptitle(f'Sentiment Analysis - {category} Category ({len(cat_data)} products)', 
                 fontsize=20, fontweight='bold', y=0.995)
    
    # Similar structure to page visualization
    # 1. Sentiment Distribution
    ax1 = plt.subplot(3, 3, 1)
    sentiment_counts = cat_data['positive_ratio'].apply(
        lambda x: 'Positive' if x > 0.5 else 'Negative' if x < 0.3 else 'Neutral'
    ).value_counts()
    
    colors = {'Positive': '#4CAF50', 'Neutral': '#FFC107', 'Negative': '#F44336'}
    pie_colors = [colors.get(label, '#999') for label in sentiment_counts.index]
    
    ax1.pie(sentiment_counts.values, labels=sentiment_counts.index, autopct='%1.1f%%',
            colors=pie_colors, startangle=90)
    ax1.set_title(f'Sentiment Distribution', fontweight='bold')
    
    # 2. Average Ratios
    ax2 = plt.subplot(3, 3, 2)
    avg_positive = cat_data['positive_ratio'].mean()
    avg_negative = cat_data['negative_ratio'].mean()
    avg_neutral = 1 - avg_positive - avg_negative
    
    bars = ax2.bar(['Positive', 'Neutral', 'Negative'], 
                   [avg_positive, avg_neutral, avg_negative],
                   color=['#4CAF50', '#FFC107', '#F44336'])
    ax2.set_ylabel('Average Ratio')
    ax2.set_title('Average Sentiment Ratios', fontweight='bold')
    ax2.set_ylim(0, 1)
    
    for bar in bars:
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.1%}', ha='center', va='bottom', fontweight='bold')
    
    # 3. Top Products
    ax3 = plt.subplot(3, 3, 3)
    top_products = cat_data.nlargest(10, 'total_mentions')[['brand', 'total_mentions', 'positive_ratio']].copy()
    top_products['label'] = top_products['brand'].str[:20]
    
    bars = ax3.barh(range(len(top_products)), top_products['total_mentions'].values)
    ax3.set_yticks(range(len(top_products)))
    ax3.set_yticklabels(top_products['label'].values, fontsize=9)
    ax3.set_xlabel('Mentions')
    ax3.set_title('Top Products by Mentions', fontweight='bold')
    ax3.invert_yaxis()
    
    for i, ratio in enumerate(top_products['positive_ratio'].values):
        if ratio > 0.5:
            bars[i].set_color('#4CAF50')
        elif ratio < 0.3:
            bars[i].set_color('#F44336')
        else:
            bars[i].set_color('#FFC107')
    
    # 4. Products by Page
    ax4 = plt.subplot(3, 3, 4)
    page_dist = cat_data['page'].value_counts().sort_index()
    
    ax4.bar(page_dist.index, page_dist.values, color='#00BCD4', edgecolor='black')
    ax4.set_xlabel('Page Number')
    ax4.set_ylabel('Number of Products')
    ax4.set_title('Products Distribution by Page', fontweight='bold')
    
    for page, count in page_dist.items():
        ax4.text(page, count, str(count), ha='center', va='bottom', fontweight='bold')
    
    # 5. Price vs Sentiment
    ax5 = plt.subplot(3, 3, 5)
    price_data = cat_data[cat_data['price'].notna()].copy()
    
    if len(price_data) > 0:
        scatter = ax5.scatter(price_data['price'], price_data['positive_ratio'],
                            s=price_data['total_mentions']*10, alpha=0.6,
                            c=price_data['positive_ratio'], cmap='RdYlGn', vmin=0, vmax=1)
        ax5.set_xlabel('Price (€)')
        ax5.set_ylabel('Positive Ratio')
        ax5.set_title('Price vs Sentiment', fontweight='bold')
        plt.colorbar(scatter, ax=ax5, label='Positive Ratio')
    
    # 6. Data Sources
    ax6 = plt.subplot(3, 3, 6)
    all_sources = {}
    for sources_str in cat_data['source_breakdown'].dropna():
        try:
            sources_dict = ast.literal_eval(sources_str)
            for source, count in sources_dict.items():
                all_sources[source] = all_sources.get(source, 0) + count
        except:
            pass
    
    if all_sources:
        sources_df = pd.DataFrame(list(all_sources.items()), 
                                 columns=['Source', 'Mentions'])
        sources_df = sources_df.sort_values('Mentions', ascending=True)
        
        ax6.barh(sources_df['Source'], sources_df['Mentions'], color='#2196F3')
        ax6.set_xlabel('Total Mentions')
        ax6.set_title('Data Sources', fontweight='bold')
    
    # 7. Mentions Distribution
    ax7 = plt.subplot(3, 3, 7)
    ax7.hist(cat_data['total_mentions'], bins=15, color='#9C27B0', alpha=0.7, edgecolor='black')
    ax7.set_xlabel('Mentions per Product')
    ax7.set_ylabel('Frequency')
    ax7.set_title('Distribution of Mentions', fontweight='bold')
    ax7.axvline(cat_data['total_mentions'].mean(), color='red', 
                linestyle='--', linewidth=2, label=f"Mean: {cat_data['total_mentions'].mean():.1f}")
    ax7.legend()
    
    # 8. Brand Comparison (if multiple brands)
    ax8 = plt.subplot(3, 3, 8)
    brand_sentiment = cat_data.groupby('brand').agg({
        'positive_ratio': 'mean',
        'product_name': 'count'
    }).reset_index()
    brand_sentiment.columns = ['brand', 'avg_positive', 'count']
    brand_sentiment = brand_sentiment[brand_sentiment['count'] >= 1].sort_values('avg_positive', ascending=False).head(10)
    
    if len(brand_sentiment) > 0:
        bars = ax8.barh(range(len(brand_sentiment)), brand_sentiment['avg_positive'].values)
        ax8.set_yticks(range(len(brand_sentiment)))
        ax8.set_yticklabels([f"{b[:15]} (n={c})" for b, c in 
                             zip(brand_sentiment['brand'].values, 
                                 brand_sentiment['count'].values)], fontsize=8)
        ax8.set_xlabel('Average Positive Ratio')
        ax8.set_title('Top Brands by Sentiment', fontweight='bold')
        ax8.set_xlim(0, 1)
        ax8.invert_yaxis()
        
        for i, val in enumerate(brand_sentiment['avg_positive'].values):
            if val > 0.5:
                bars[i].set_color('#4CAF50')
            elif val < 0.3:
                bars[i].set_color('#F44336')
            else:
                bars[i].set_color('#FFC107')
    
    # 9. Summary Statistics
    ax9 = plt.subplot(3, 3, 9)
    ax9.axis('off')
    
    stats_text = f"""
    📊 {category.upper()} CATEGORY SUMMARY
    
    Total Products: {len(cat_data)}
    Pages: {cat_data['page'].nunique()}
    Brands: {cat_data['brand'].nunique()}
    
    Total Mentions: {cat_data['total_mentions'].sum():.0f}
    Avg Mentions: {cat_data['total_mentions'].mean():.1f}
    
    Sentiment:
    • Positive: {(cat_data['positive_ratio'] > 0.5).sum()} ({(cat_data['positive_ratio'] > 0.5).sum()/len(cat_data)*100:.1f}%)
    • Neutral: {((cat_data['positive_ratio'] >= 0.3) & (cat_data['positive_ratio'] <= 0.5)).sum()}
    • Negative: {(cat_data['positive_ratio'] < 0.3).sum()} ({(cat_data['positive_ratio'] < 0.3).sum()/len(cat_data)*100:.1f}%)
    
    Avg Positive: {cat_data['positive_ratio'].mean():.1%}
    Avg Negative: {cat_data['negative_ratio'].mean():.1%}
    
    Price Range: €{cat_data['price'].min():.2f} - €{cat_data['price'].max():.2f}
    Avg Price: €{cat_data['price'].mean():.2f}
    """
    
    ax9.text(0.1, 0.5, stats_text, fontsize=11, verticalalignment='center',
             family='monospace', bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.3))
    
    plt.tight_layout()
    
    # Save figure (sanitize filename)
    safe_category = category.replace('/', '_').replace(' ', '_')
    filename = f'{output_prefix}_{safe_category}_analysis.png'
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"✅ Saved: {filename}")
    plt.close()

def main():
    """Main execution"""
    print("\n" + "="*70)
    print("🎨 Comprehensive Visualization Generator")
    print("="*70 + "\n")
    
    # Load and merge data
    df = load_and_merge_data()
    
    # Get unique pages and categories
    pages = sorted(df['page'].dropna().unique())
    categories = sorted(df['category'].unique())
    
    print(f"\n📄 Found {len(pages)} pages: {pages}")
    print(f"📦 Found {len(categories)} categories")
    
    # Create page-by-page visualizations
    print("\n" + "="*70)
    print("Creating Page-by-Page Visualizations...")
    print("="*70)
    for page in pages:
        create_page_visualization(df, page)
    
    # Create overall visualization
    print("\n" + "="*70)
    print("Creating Overall Visualization...")
    print("="*70)
    create_overall_visualization(df)
    
    # Create category visualizations
    print("\n" + "="*70)
    print("Creating Category Visualizations...")
    print("="*70)
    for category in categories:
        create_category_visualization(df, category)
    
    print("\n" + "="*70)
    print("✅ ALL VISUALIZATIONS COMPLETE!")
    print("="*70)
    print(f"\n📁 Generated files:")
    print(f"   • {len(pages)} page visualizations (page_X_analysis.png)")
    print(f"   • 1 overall visualization (overall_analysis.png)")
    print(f"   • {len(categories)} category visualizations (category_X_analysis.png)")
    print(f"\n📊 Total: {len(pages) + 1 + len(categories)} visualization files\n")

if __name__ == "__main__":
    main()
