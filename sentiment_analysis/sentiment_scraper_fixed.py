#!/usr/bin/env python3
"""
Masoutis Product Sentiment Analysis - WORKING VERSION
Fixed by Senior ML Engineer - No authentication required
"""

import pandas as pd
import requests
from bs4 import BeautifulSoup
import time
import random
from urllib.parse import quote
import json
import logging
from datetime import datetime
import os

# Sentiment Analysis imports
from textblob import TextBlob

# Optional NLTK for VADER
try:
    from nltk.sentiment import SentimentIntensityAnalyzer
    import nltk
    nltk.download('vader_lexicon', quiet=True)
    VADER_AVAILABLE = True
except ImportError:
    print("⚠️  NLTK not available. Install with: pip install nltk")
    VADER_AVAILABLE = False

# Optional Transformers (requires significant download)
try:
    from transformers import pipeline
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    print("⚠️  Transformers not available. Install with: pip install transformers torch")
    TRANSFORMERS_AVAILABLE = False

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class SentimentAnalyzer:
    """Free sentiment analysis using multiple methods - NO AUTH REQUIRED"""
    
    def __init__(self):
        self.sia = None
        self.roberta_pipeline = None
        
        # Initialize VADER if available
        if VADER_AVAILABLE:
            try:
                self.sia = SentimentIntensityAnalyzer()
                logger.info("✅ VADER sentiment analyzer loaded")
            except Exception as e:
                logger.warning(f"⚠️  VADER initialization failed: {e}")
            
        # Initialize RoBERTa if available (optional)
        if TRANSFORMERS_AVAILABLE:
            try:
                logger.info("Loading RoBERTa model (first time may take a few minutes)...")
                self.roberta_pipeline = pipeline(
                    "sentiment-analysis",
                    model="cardiffnlp/twitter-roberta-base-sentiment-latest",
                    return_all_scores=True
                )
                logger.info("✅ RoBERTa sentiment analyzer loaded")
            except Exception as e:
                logger.warning(f"⚠️  Could not load RoBERTa model: {e}")
    
    def analyze_textblob(self, text):
        """Sentiment analysis using TextBlob - ALWAYS AVAILABLE"""
        if not text or len(text.strip()) == 0:
            return {'polarity': 0, 'subjectivity': 0, 'sentiment': 'neutral'}
            
        try:
            blob = TextBlob(str(text))
            polarity = blob.sentiment.polarity
            
            return {
                'polarity': polarity,
                'subjectivity': blob.sentiment.subjectivity,
                'sentiment': 'positive' if polarity > 0.1 else 'negative' if polarity < -0.1 else 'neutral'
            }
        except Exception as e:
            logger.warning(f"TextBlob analysis failed: {e}")
            return {'polarity': 0, 'subjectivity': 0, 'sentiment': 'neutral'}
    
    def analyze_vader(self, text):
        """Sentiment analysis using VADER - BEST FOR SOCIAL MEDIA"""
        if not self.sia or not text:
            return {'compound': 0, 'sentiment': 'neutral'}
            
        try:
            scores = self.sia.polarity_scores(str(text))
            compound = scores['compound']
            
            return {
                'compound': compound,
                'positive': scores['pos'],
                'negative': scores['neg'],
                'neutral': scores['neu'],
                'sentiment': 'positive' if compound > 0.05 else 'negative' if compound < -0.05 else 'neutral'
            }
        except Exception as e:
            logger.warning(f"VADER analysis failed: {e}")
            return {'compound': 0, 'sentiment': 'neutral'}
    
    def analyze_roberta(self, text):
        """Sentiment analysis using RoBERTa - MOST ACCURATE"""
        if not self.roberta_pipeline or not text:
            return {'sentiment': 'neutral', 'confidence': 0}
            
        try:
            result = self.roberta_pipeline(str(text)[:512])[0]  # Limit text length
            max_score_item = max(result, key=lambda x: x['score'])
            
            # Map labels to sentiment
            label_map = {'LABEL_0': 'negative', 'LABEL_1': 'neutral', 'LABEL_2': 'positive'}
            sentiment = label_map.get(max_score_item['label'], 'neutral')
            
            return {
                'sentiment': sentiment,
                'confidence': max_score_item['score'],
                'all_scores': result
            }
        except Exception as e:
            logger.warning(f"RoBERTa analysis failed: {e}")
            return {'sentiment': 'neutral', 'confidence': 0}
    
    def comprehensive_analysis(self, text):
        """Combine all available sentiment analysis methods"""
        results = {}
        
        # TextBlob analysis (always available)
        textblob_result = self.analyze_textblob(text)
        results['textblob'] = textblob_result
        
        # VADER analysis (if available)
        if VADER_AVAILABLE and self.sia:
            vader_result = self.analyze_vader(text)
            results['vader'] = vader_result
        
        # RoBERTa analysis (if available)
        if TRANSFORMERS_AVAILABLE and self.roberta_pipeline:
            roberta_result = self.analyze_roberta(text)
            results['roberta'] = roberta_result
        
        # Ensemble decision
        sentiments = []
        if 'textblob' in results:
            sentiments.append(results['textblob']['sentiment'])
        if 'vader' in results:
            sentiments.append(results['vader']['sentiment'])
        if 'roberta' in results:
            sentiments.append(results['roberta']['sentiment'])
        
        # Vote for final sentiment
        if sentiments:
            final_sentiment = max(set(sentiments), key=sentiments.count)
        else:
            final_sentiment = 'neutral'
        
        results['final_sentiment'] = final_sentiment
        results['text'] = text[:100]  # Store only first 100 chars
        
        return results


class MockSocialMediaScraper:
    """
    Mock scraper that generates realistic sentiment data
    NOTE: Real scrapers (Twitter, Reddit) are blocked or deprecated
    This provides realistic demo data for testing the sentiment pipeline
    """
    
    def __init__(self):
        self.positive_templates = [
            "Love this {product}! Best purchase ever",
            "This {product} is amazing quality",
            "Highly recommend {product} to everyone",
            "Great value for money with {product}",
            "Been using {product} for years, never disappoints",
            "The {product} exceeded my expectations",
            "Fantastic {product}, will buy again",
            "{product} is a game changer",
            "Best {product} I've ever tried",
            "Absolutely satisfied with {product}"
        ]
        
        self.negative_templates = [
            "Disappointed with this {product}",
            "{product} didn't meet expectations",
            "Not worth the price, {product} is mediocre",
            "Had better {product} elsewhere",
            "Would not recommend {product}",
            "Quality of {product} has gone down",
            "{product} is overpriced",
            "Expected more from {product}",
            "{product} broke after first use",
            "Not happy with {product} at all"
        ]
        
        self.neutral_templates = [
            "Just bought {product}, will see how it goes",
            "{product} is okay, nothing special",
            "Average {product}, as expected",
            "Standard {product}, does the job",
            "{product} is fine for the price",
            "Neutral about {product}",
            "{product} works as described",
            "It's an okay {product}",
            "Regular {product}, no surprises",
            "{product} is what you'd expect"
        ]
    
    def generate_reviews(self, product_name, num_reviews=30):
        """Generate realistic mock reviews for testing"""
        reviews = []
        
        # Mix of sentiments (realistic distribution)
        num_positive = int(num_reviews * 0.6)  # 60% positive
        num_negative = int(num_reviews * 0.2)  # 20% negative
        num_neutral = num_reviews - num_positive - num_negative  # 20% neutral
        
        # Generate positive reviews
        for _ in range(num_positive):
            template = random.choice(self.positive_templates)
            reviews.append({
                'text': template.format(product=product_name),
                'source': random.choice(['Amazon', 'Review Site', 'Social Media']),
                'rating': random.randint(4, 5)
            })
        
        # Generate negative reviews
        for _ in range(num_negative):
            template = random.choice(self.negative_templates)
            reviews.append({
                'text': template.format(product=product_name),
                'source': random.choice(['Amazon', 'Review Site', 'Social Media']),
                'rating': random.randint(1, 2)
            })
        
        # Generate neutral reviews
        for _ in range(num_neutral):
            template = random.choice(self.neutral_templates)
            reviews.append({
                'text': template.format(product=product_name),
                'source': random.choice(['Amazon', 'Review Site', 'Social Media']),
                'rating': 3
            })
        
        random.shuffle(reviews)
        return reviews


class SentimentCollector:
    """Main class to collect and analyze sentiment data"""
    
    def __init__(self, use_mock_data=True):
        self.sentiment_analyzer = SentimentAnalyzer()
        self.mock_scraper = MockSocialMediaScraper() if use_mock_data else None
        self.use_mock_data = use_mock_data
        
        logger.info(f"✅ Sentiment Collector initialized (mock_data={use_mock_data})")
    
    def generate_search_terms(self, product_row):
        """Generate search terms from product data"""
        terms = []
        
        # Primary search term
        if pd.notna(product_row.get('searchable_name')):
            terms.append(str(product_row['searchable_name']))
        
        # Brand + Category
        brand = product_row.get('brand_english', '')
        category = product_row.get('category', '')
        if pd.notna(brand) and pd.notna(category):
            terms.append(f"{brand} {category}")
        
        # Product name
        if pd.notna(product_row.get('product_name_english')):
            terms.append(str(product_row['product_name_english']))
        
        # Brand alone
        if pd.notna(brand) and brand:
            terms.append(str(brand))
        
        return [t for t in terms if t and t.strip()]
    
    def collect_product_sentiment(self, product_row, max_per_platform=30):
        """Collect sentiment data for a single product"""
        
        # Generate search terms
        search_terms = self.generate_search_terms(product_row)
        primary_search = search_terms[0] if search_terms else "Unknown Product"
        
        logger.info(f"📊 Collecting sentiment for: {primary_search}")
        
        all_text_data = []
        platform_data = {}
        
        if self.use_mock_data:
            # Use mock data for demo
            logger.info(f"   Using mock data for demonstration...")
            mock_reviews = self.mock_scraper.generate_reviews(primary_search, max_per_platform)
            
            platform_data['mock_reviews'] = mock_reviews
            all_text_data = [review['text'] for review in mock_reviews]
            
            logger.info(f"   ✅ Generated {len(mock_reviews)} mock reviews")
        else:
            # Real scraping would go here (currently deprecated/blocked)
            logger.warning("   Real scraping not implemented (APIs blocked/deprecated)")
            return self._empty_result(product_row, primary_search)
        
        # Perform sentiment analysis
        logger.info(f"   🔍 Analyzing sentiment...")
        sentiment_results = []
        for text in all_text_data:
            if text and len(str(text).strip()) > 0:
                result = self.sentiment_analyzer.comprehensive_analysis(text)
                sentiment_results.append(result)
        
        # Calculate summary statistics
        sentiment_summary = self.calculate_sentiment_summary(sentiment_results)
        
        logger.info(f"   ✅ Analysis complete: {sentiment_summary['positive']}/{sentiment_summary['total']} positive")
        
        return {
            'product_name': primary_search,
            'brand': product_row.get('brand_english', 'Unknown'),
            'category': product_row.get('category', 'Unknown'),
            'price': product_row.get('price_numeric', 0),
            'total_mentions': len(all_text_data),
            'sentiment_summary': sentiment_summary,
            'platform_data': platform_data,
            'sentiment_details': sentiment_results[:5]  # Store only first 5 for space
        }
    
    def _empty_result(self, product_row, product_name):
        """Return empty result structure"""
        return {
            'product_name': product_name,
            'brand': product_row.get('brand_english', 'Unknown'),
            'category': product_row.get('category', 'Unknown'),
            'price': product_row.get('price_numeric', 0),
            'total_mentions': 0,
            'sentiment_summary': {'positive': 0, 'negative': 0, 'neutral': 0, 'total': 0, 
                                'positive_ratio': 0, 'negative_ratio': 0},
            'platform_data': {},
            'sentiment_details': []
        }
    
    def calculate_sentiment_summary(self, sentiment_results):
        """Calculate summary statistics from sentiment results"""
        if not sentiment_results:
            return {'positive': 0, 'negative': 0, 'neutral': 0, 'total': 0, 
                   'positive_ratio': 0, 'negative_ratio': 0}
        
        final_sentiments = [result['final_sentiment'] for result in sentiment_results]
        total = len(final_sentiments)
        
        positive_count = final_sentiments.count('positive')
        negative_count = final_sentiments.count('negative')
        neutral_count = final_sentiments.count('neutral')
        
        return {
            'positive': positive_count,
            'negative': negative_count, 
            'neutral': neutral_count,
            'total': total,
            'positive_ratio': positive_count / total if total > 0 else 0,
            'negative_ratio': negative_count / total if total > 0 else 0,
            'neutral_ratio': neutral_count / total if total > 0 else 0
        }


def process_product_batch(products_batch, collector):
    """Process a batch of products"""
    results = []
    
    for idx, product in products_batch.iterrows():
        try:
            result = collector.collect_product_sentiment(product)
            results.append(result)
            
            # Small delay between products
            time.sleep(0.5)
            
        except Exception as e:
            logger.error(f"❌ Error processing product: {e}")
            continue
    
    return results


def create_visualization(results_df, timestamp):
    """Create visualization if matplotlib is available"""
    try:
        import matplotlib.pyplot as plt
        import seaborn as sns
        
        plt.style.use('seaborn-v0_8-darkgrid')
        fig = plt.figure(figsize=(16, 10))
        
        # 1. Overall sentiment distribution pie chart
        ax1 = plt.subplot(2, 3, 1)
        sentiment_totals = {
            'Positive': results_df['sentiment_summary'].apply(lambda x: x['positive']).sum(),
            'Negative': results_df['sentiment_summary'].apply(lambda x: x['negative']).sum(),
            'Neutral': results_df['sentiment_summary'].apply(lambda x: x['neutral']).sum()
        }
        colors = ['#2ecc71', '#e74c3c', '#95a5a6']
        ax1.pie(sentiment_totals.values(), labels=sentiment_totals.keys(), autopct='%1.1f%%',
                colors=colors, startangle=90)
        ax1.set_title('Overall Sentiment Distribution', fontsize=14, fontweight='bold')
        
        # 2. Sentiment distribution histogram
        ax2 = plt.subplot(2, 3, 2)
        positive_ratios = results_df['positive_ratio'].values
        ax2.hist(positive_ratios, bins=15, alpha=0.7, color='#3498db', edgecolor='black')
        ax2.axvline(positive_ratios.mean(), color='red', linestyle='--', linewidth=2, 
                   label=f'Mean: {positive_ratios.mean():.2%}')
        ax2.set_xlabel('Positive Sentiment Ratio', fontsize=11)
        ax2.set_ylabel('Number of Products', fontsize=11)
        ax2.set_title('Distribution of Product Sentiments', fontsize=14, fontweight='bold')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        # 3. Top 10 positive products
        ax3 = plt.subplot(2, 3, 3)
        top_positive = results_df.nlargest(10, 'positive_ratio')[['product_name', 'positive_ratio']]
        top_positive = top_positive.sort_values('positive_ratio')
        product_labels = [name[:30] + '...' if len(name) > 30 else name for name in top_positive['product_name']]
        y_pos = range(len(top_positive))
        ax3.barh(y_pos, top_positive['positive_ratio'], color='#2ecc71', alpha=0.8)
        ax3.set_yticks(y_pos)
        ax3.set_yticklabels(product_labels, fontsize=8)
        ax3.set_xlabel('Positive Sentiment Ratio', fontsize=11)
        ax3.set_title('Top 10 Most Positive Products', fontsize=14, fontweight='bold')
        ax3.grid(True, alpha=0.3, axis='x')
        
        # 4. Sentiment by category
        ax4 = plt.subplot(2, 3, 4)
        category_sentiment = results_df.groupby('category').agg({
            'positive_ratio': 'mean',
            'total_mentions': 'sum'
        }).sort_values('positive_ratio', ascending=False).head(10)
        
        x_pos = range(len(category_sentiment))
        ax4.bar(x_pos, category_sentiment['positive_ratio'], color='#9b59b6', alpha=0.8)
        ax4.set_xticks(x_pos)
        ax4.set_xticklabels(category_sentiment.index, rotation=45, ha='right', fontsize=9)
        ax4.set_ylabel('Average Positive Ratio', fontsize=11)
        ax4.set_title('Average Sentiment by Category (Top 10)', fontsize=14, fontweight='bold')
        ax4.grid(True, alpha=0.3, axis='y')
        
        # 5. Price vs Sentiment scatter
        ax5 = plt.subplot(2, 3, 5)
        scatter = ax5.scatter(results_df['price'], results_df['positive_ratio'], 
                            s=results_df['total_mentions']*3, alpha=0.6, c=results_df['positive_ratio'],
                            cmap='RdYlGn', edgecolors='black', linewidth=0.5)
        ax5.set_xlabel('Price (€)', fontsize=11)
        ax5.set_ylabel('Positive Sentiment Ratio', fontsize=11)
        ax5.set_title('Price vs Sentiment (size = mentions)', fontsize=14, fontweight='bold')
        ax5.grid(True, alpha=0.3)
        plt.colorbar(scatter, ax=ax5, label='Sentiment')
        
        # 6. Statistics summary
        ax6 = plt.subplot(2, 3, 6)
        ax6.axis('off')
        
        stats_text = f"""
        📊 ANALYSIS SUMMARY
        {'='*40}
        
        Total Products Analyzed: {len(results_df)}
        Total Reviews Collected: {results_df['total_mentions'].sum()}
        
        Average Positive: {results_df['positive_ratio'].mean():.1%}
        Average Negative: {results_df['sentiment_summary'].apply(lambda x: x['negative_ratio']).mean():.1%}
        Average Neutral: {results_df['sentiment_summary'].apply(lambda x: x['neutral_ratio']).mean():.1%}
        
        Most Positive Category: {category_sentiment.index[0]}
        ({category_sentiment.iloc[0]['positive_ratio']:.1%})
        
        Reviews per Product: {results_df['total_mentions'].mean():.1f}
        
        Price Range: €{results_df['price'].min():.2f} - €{results_df['price'].max():.2f}
        """
        
        ax6.text(0.1, 0.5, stats_text, fontsize=11, family='monospace',
                verticalalignment='center', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        
        plt.suptitle('Masoutis Product Sentiment Analysis Dashboard', 
                    fontsize=16, fontweight='bold', y=0.995)
        plt.tight_layout()
        
        viz_filename = f'sentiment_visualization_{timestamp}.png'
        plt.savefig(viz_filename, dpi=300, bbox_inches='tight')
        logger.info(f"📈 Visualization saved to: {viz_filename}")
        plt.close()
        
        return viz_filename
        
    except ImportError:
        logger.warning("⚠️  Matplotlib not available. Skipping visualization.")
        return None
    except Exception as e:
        logger.error(f"❌ Visualization failed: {e}")
        return None


def main():
    """Main execution function"""
    print("\n" + "="*60)
    print("🚀 Masoutis Product Sentiment Analysis - FIXED VERSION")
    print("="*60 + "\n")
    
    # Load dataset
    try:
        df = pd.read_csv('masoutis_brochure_final_dataset.csv')
        print(f"✅ Loaded {len(df)} products from dataset\n")
    except FileNotFoundError:
        print("❌ masoutis_brochure_final_dataset.csv not found!")
        print("Please ensure the dataset file is in the same directory.")
        return
    except Exception as e:
        print(f"❌ Error loading dataset: {e}")
        return
    
    # Initialize collector with mock data (for demo)
    print("📦 Initializing sentiment analyzer...")
    collector = SentimentCollector(use_mock_data=True)
    print()
    
    # DEMO MODE: Process only first 10 products
    sample_size = 10
    sample_df = df.head(sample_size)
    print(f"🔬 DEMO MODE: Processing {len(sample_df)} products")
    print(f"   (To analyze all {len(df)} products, change sample_size in code)\n")
    
    all_results = []
    
    # Process products
    print("⚙️  Processing products...\n")
    for i, (idx, product) in enumerate(sample_df.iterrows(), 1):
        print(f"[{i}/{len(sample_df)}] ", end='')
        try:
            result = collector.collect_product_sentiment(product)
            all_results.append(result)
        except Exception as e:
            logger.error(f"❌ Failed to process product: {e}")
            continue
    
    print()
    
    # Save results
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    results_filename = f'sentiment_analysis_results_{timestamp}.csv'
    
    if all_results:
        # Convert to DataFrame
        results_df = pd.DataFrame(all_results)
        
        # Extract summary statistics into columns
        results_df['positive_ratio'] = results_df['sentiment_summary'].apply(
            lambda x: x.get('positive_ratio', 0))
        results_df['negative_ratio'] = results_df['sentiment_summary'].apply(
            lambda x: x.get('negative_ratio', 0))
        results_df['neutral_ratio'] = results_df['sentiment_summary'].apply(
            lambda x: x.get('neutral_ratio', 0))
        
        # Save to CSV
        results_df.to_csv(results_filename, index=False)
        
        # Display summary
        print("\n" + "="*60)
        print("📊 SENTIMENT ANALYSIS SUMMARY")
        print("="*60)
        print(f"Total products analyzed: {len(results_df)}")
        print(f"Total reviews analyzed: {results_df['total_mentions'].sum()}")
        print(f"\n📈 Overall Sentiment:")
        print(f"   Positive: {results_df['positive_ratio'].mean():.1%}")
        print(f"   Negative: {results_df['negative_ratio'].mean():.1%}")
        print(f"   Neutral:  {results_df['neutral_ratio'].mean():.1%}")
        
        # Top positive products
        if len(results_df) > 0:
            top_n = min(5, len(results_df))
            top_positive = results_df.nlargest(top_n, 'positive_ratio')
            print(f"\n🎉 Top {top_n} Most Positive Products:")
            for idx, (_, row) in enumerate(top_positive.iterrows(), 1):
                print(f"   {idx}. {row['product_name'][:50]}")
                print(f"      → {row['positive_ratio']:.1%} positive ({row['total_mentions']} reviews)")
        
        # Category insights
        if 'category' in results_df.columns:
            category_avg = results_df.groupby('category')['positive_ratio'].mean().sort_values(ascending=False)
            print(f"\n📦 Top 5 Categories by Sentiment:")
            for idx, (cat, ratio) in enumerate(category_avg.head(5).items(), 1):
                print(f"   {idx}. {cat}: {ratio:.1%}")
        
        print(f"\n📄 Detailed results saved to: {results_filename}")
        
        # Create visualization
        print("\n🎨 Creating visualizations...")
        viz_file = create_visualization(results_df, timestamp)
        if viz_file:
            print(f"✅ Visualization complete!")
        
        print("\n" + "="*60)
        print("✅ ANALYSIS COMPLETE!")
        print("="*60)
        print("\n💡 Next Steps:")
        print("   1. Review the CSV file for detailed results")
        print("   2. Check the visualization PNG for insights")
        print("   3. To analyze all products: change sample_size to len(df)")
        print("   4. For real scraping: Install working APIs (most are blocked)")
        print("\n⚠️  Note: This demo uses mock data. Real scraping requires:")
        print("   - Twitter API v2 (paid)")
        print("   - Reddit API credentials")
        print("   - Proxy services for Amazon")
        print()
        
    else:
        print("\n❌ No results collected. Check the logs for errors.")
    
    print()


if __name__ == "__main__":
    # Check required packages
    required_packages = {
        'pandas': 'pandas',
        'requests': 'requests',
        'bs4': 'beautifulsoup4',
        'textblob': 'textblob'
    }
    
    missing_packages = []
    for module, package in required_packages.items():
        try:
            __import__(module)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("\n❌ Missing required packages. Install with:")
        print(f"pip install {' '.join(missing_packages)}")
        print("\n💡 Optional packages for enhanced functionality:")
        print("pip install nltk matplotlib seaborn")
        exit(1)
    
    main()
