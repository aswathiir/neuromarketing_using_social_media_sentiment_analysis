#!/usr/bin/env python3
"""
Masoutis Product Sentiment Analysis & Preference Scraper
Complete FREE implementation using open source tools
"""

import pandas as pd
import requests
from bs4 import BeautifulSoup
import time
import random
from urllib.parse import quote
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
import logging
from datetime import datetime
import os

# Sentiment Analysis imports
from textblob import TextBlob
try:
    from nltk.sentiment import SentimentIntensityAnalyzer
    import nltk
    nltk.download('vader_lexicon', quiet=True)
    VADER_AVAILABLE = True
except ImportError:
    print("NLTK not available. Install with: pip install nltk")
    VADER_AVAILABLE = False

try:
    from transformers import pipeline
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    print("Transformers not available. Install with: pip install transformers")
    TRANSFORMERS_AVAILABLE = False

# Social Media Scraping imports
try:
    import snscrape.modules.twitter as sntwitter
    SNSCRAPE_AVAILABLE = True
except ImportError:
    print("snscrape not available. Install with: pip install snscrape")
    SNSCRAPE_AVAILABLE = False

# Reddit scraping
try:
    from psaw import PushshiftAPI
    REDDIT_AVAILABLE = True
except ImportError:
    print("psaw not available. Install with: pip install psaw")
    REDDIT_AVAILABLE = False

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class SentimentAnalyzer:
    """Free sentiment analysis using multiple methods"""
    
    def __init__(self):
        self.sia = None
        self.roberta_pipeline = None
        
        # Initialize VADER if available
        if VADER_AVAILABLE:
            self.sia = SentimentIntensityAnalyzer()
            
        # Initialize RoBERTa if available
        if TRANSFORMERS_AVAILABLE:
            try:
                self.roberta_pipeline = pipeline(
                    "sentiment-analysis",
                    model="cardiffnlp/twitter-roberta-base-sentiment-latest",
                    return_all_scores=True
                )
            except Exception as e:
                logger.warning(f"Could not load RoBERTa model: {e}")
    
    def analyze_textblob(self, text):
        """Sentiment analysis using TextBlob"""
        if not text or len(text.strip()) == 0:
            return {'polarity': 0, 'subjectivity': 0, 'sentiment': 'neutral'}
            
        blob = TextBlob(text)
        polarity = blob.sentiment.polarity
        
        return {
            'polarity': polarity,
            'subjectivity': blob.sentiment.subjectivity,
            'sentiment': 'positive' if polarity > 0.1 else 'negative' if polarity < -0.1 else 'neutral'
        }
    
    def analyze_vader(self, text):
        """Sentiment analysis using VADER"""
        if not self.sia or not text:
            return {'compound': 0, 'sentiment': 'neutral'}
            
        scores = self.sia.polarity_scores(text)
        compound = scores['compound']
        
        return {
            'compound': compound,
            'positive': scores['pos'],
            'negative': scores['neg'],
            'neutral': scores['neu'],
            'sentiment': 'positive' if compound > 0.05 else 'negative' if compound < -0.05 else 'neutral'
        }
    
    def analyze_roberta(self, text):
        """Sentiment analysis using RoBERTa"""
        if not self.roberta_pipeline or not text:
            return {'sentiment': 'neutral', 'confidence': 0}
            
        try:
            result = self.roberta_pipeline(text[:512])[0]  # Limit text length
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
        
        # TextBlob analysis
        textblob_result = self.analyze_textblob(text)
        results['textblob'] = textblob_result
        
        # VADER analysis
        if VADER_AVAILABLE:
            vader_result = self.analyze_vader(text)
            results['vader'] = vader_result
        
        # RoBERTa analysis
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
        results['text'] = text
        
        return results

class AmazonScraper:
    """Free Amazon review scraper"""
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
    
    def search_products(self, search_term, max_products=5):
        """Search for products on Amazon"""
        try:
            search_url = f"https://www.amazon.com/s?k={quote(search_term)}"
            response = requests.get(search_url, headers=self.headers)
            
            if response.status_code != 200:
                logger.warning(f"Amazon search failed with status {response.status_code}")
                return []
            
            soup = BeautifulSoup(response.content, 'html.parser')
            products = []
            
            # Find product containers
            product_containers = soup.find_all('div', {'data-component-type': 's-search-result'})
            
            for container in product_containers[:max_products]:
                try:
                    # Extract product info
                    title_elem = container.find('h2', class_='s-size-mini')
                    if title_elem:
                        link_elem = title_elem.find('a')
                        if link_elem:
                            title = title_elem.get_text().strip()
                            product_url = 'https://www.amazon.com' + link_elem['href']
                            
                            # Extract ASIN from URL
                            asin = self.extract_asin(product_url)
                            
                            products.append({
                                'title': title,
                                'url': product_url,
                                'asin': asin
                            })
                except Exception as e:
                    continue
            
            return products
            
        except Exception as e:
            logger.error(f"Error searching Amazon products: {e}")
            return []
    
    def extract_asin(self, url):
        """Extract ASIN from Amazon URL"""
        try:
            if '/dp/' in url:
                return url.split('/dp/')[1].split('/')[0].split('?')[0]
            elif '/gp/product/' in url:
                return url.split('/gp/product/')[1].split('/')[0].split('?')[0]
        except:
            pass
        return None
    
    def get_reviews(self, asin, max_reviews=20):
        """Get reviews for a specific ASIN"""
        if not asin:
            return []
            
        try:
            reviews_url = f"https://www.amazon.com/product-reviews/{asin}/"
            response = requests.get(reviews_url, headers=self.headers)
            
            if response.status_code != 200:
                return []
            
            soup = BeautifulSoup(response.content, 'html.parser')
            reviews = []
            
            review_containers = soup.find_all('div', {'data-hook': 'review'})
            
            for container in review_containers[:max_reviews]:
                try:
                    # Extract review data
                    title_elem = container.find('a', {'data-hook': 'review-title'})
                    body_elem = container.find('span', {'data-hook': 'review-body'})
                    rating_elem = container.find('i', {'data-hook': 'review-star-rating'})
                    
                    if title_elem and body_elem:
                        title = title_elem.get_text().strip()
                        body = body_elem.get_text().strip()
                        
                        # Extract rating
                        rating = 0
                        if rating_elem:
                            rating_text = rating_elem.get_text()
                            try:
                                rating = float(rating_text.split()[0])
                            except:
                                pass
                        
                        reviews.append({
                            'title': title,
                            'body': body,
                            'rating': rating,
                            'full_text': f"{title} {body}"
                        })
                except Exception as e:
                    continue
            
            return reviews
            
        except Exception as e:
            logger.error(f"Error getting Amazon reviews for ASIN {asin}: {e}")
            return []

class TwitterScraper:
    """Free Twitter scraper using snscrape"""
    
    def scrape_tweets(self, search_term, max_tweets=50):
        """Scrape tweets using snscrape"""
        if not SNSCRAPE_AVAILABLE:
            logger.warning("snscrape not available for Twitter scraping")
            return []
        
        try:
            tweets_data = []
            query = f"{search_term} lang:en -is:retweet"
            
            for i, tweet in enumerate(sntwitter.TwitterSearchScraper(query).get_items()):
                if i >= max_tweets:
                    break
                
                tweets_data.append({
                    'text': tweet.rawContent,
                    'date': tweet.date,
                    'likes': tweet.likeCount or 0,
                    'retweets': tweet.retweetCount or 0,
                    'url': tweet.url
                })
            
            logger.info(f"Scraped {len(tweets_data)} tweets for '{search_term}'")
            return tweets_data
            
        except Exception as e:
            logger.error(f"Error scraping Twitter for '{search_term}': {e}")
            return []

class RedditScraper:
    """Free Reddit scraper using Pushshift API"""
    
    def __init__(self):
        self.api = None
        if REDDIT_AVAILABLE:
            self.api = PushshiftAPI()
    
    def scrape_posts(self, search_term, subreddits=['food', 'cooking', 'greece'], max_posts=20):
        """Scrape Reddit posts"""
        if not REDDIT_AVAILABLE or not self.api:
            logger.warning("Reddit scraping not available")
            return []
        
        try:
            reddit_data = []
            
            for subreddit in subreddits:
                try:
                    submissions = list(self.api.search_submissions(
                        q=search_term,
                        subreddit=subreddit,
                        limit=max_posts // len(subreddits)
                    ))
                    
                    for submission in submissions:
                        reddit_data.append({
                            'title': submission.title,
                            'text': submission.selftext or '',
                            'score': submission.score,
                            'num_comments': submission.num_comments,
                            'subreddit': submission.subreddit,
                            'full_text': f"{submission.title} {submission.selftext or ''}"
                        })
                        
                except Exception as e:
                    logger.warning(f"Error scraping subreddit {subreddit}: {e}")
                    continue
            
            logger.info(f"Scraped {len(reddit_data)} Reddit posts for '{search_term}'")
            return reddit_data
            
        except Exception as e:
            logger.error(f"Error scraping Reddit for '{search_term}': {e}")
            return []

class YelpScraper:
    """Free Yelp scraper (basic implementation)"""
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    
    def search_businesses(self, search_term, location="Greece", max_results=5):
        """Search for businesses on Yelp"""
        try:
            # This is a basic implementation - for production use, consider using Yelp API
            search_url = f"https://www.yelp.com/search?find_desc={quote(search_term)}&find_loc={quote(location)}"
            
            # Note: This is a simplified example. Yelp has anti-bot measures.
            # For production, consider using official Yelp API or professional scraping services
            
            logger.info(f"Would search Yelp for: {search_term} in {location}")
            return []  # Placeholder
            
        except Exception as e:
            logger.error(f"Error searching Yelp: {e}")
            return []

class SentimentCollector:
    """Main class to collect and analyze sentiment data"""
    
    def __init__(self):
        self.sentiment_analyzer = SentimentAnalyzer()
        self.amazon_scraper = AmazonScraper()
        self.twitter_scraper = TwitterScraper()
        self.reddit_scraper = RedditScraper()
        self.yelp_scraper = YelpScraper()
    
    def collect_product_sentiment(self, product_row, max_per_platform=20):
        """Collect sentiment data for a single product"""
        product_name = product_row['searchable_name']
        search_terms = eval(product_row['search_terms']) if isinstance(product_row['search_terms'], str) else product_row['search_terms']
        
        logger.info(f"Collecting sentiment for: {product_name}")
        
        all_text_data = []
        platform_data = {}
        
        # Collect from Amazon
        try:
            amazon_data = []
            primary_search = search_terms[0] if search_terms else product_name
            
            products = self.amazon_scraper.search_products(primary_search)
            for product in products[:2]:  # Limit to top 2 products
                reviews = self.amazon_scraper.get_reviews(product['asin'], max_per_platform//2)
                amazon_data.extend(reviews)
                time.sleep(1)  # Rate limiting
            
            platform_data['amazon'] = amazon_data
            all_text_data.extend([item['full_text'] for item in amazon_data])
            logger.info(f"Collected {len(amazon_data)} Amazon reviews")
            
        except Exception as e:
            logger.error(f"Amazon collection failed: {e}")
            platform_data['amazon'] = []
        
        # Collect from Twitter
        try:
            twitter_data = self.twitter_scraper.scrape_tweets(primary_search, max_per_platform)
            platform_data['twitter'] = twitter_data
            all_text_data.extend([item['text'] for item in twitter_data])
            
        except Exception as e:
            logger.error(f"Twitter collection failed: {e}")
            platform_data['twitter'] = []
        
        # Collect from Reddit
        try:
            reddit_data = self.reddit_scraper.scrape_posts(primary_search, max_posts=max_per_platform)
            platform_data['reddit'] = reddit_data
            all_text_data.extend([item['full_text'] for item in reddit_data])
            
        except Exception as e:
            logger.error(f"Reddit collection failed: {e}")
            platform_data['reddit'] = []
        
        # Perform sentiment analysis
        sentiment_results = []
        for text in all_text_data:
            if text and len(text.strip()) > 0:
                result = self.sentiment_analyzer.comprehensive_analysis(text)
                sentiment_results.append(result)
        
        # Calculate summary statistics
        sentiment_summary = self.calculate_sentiment_summary(sentiment_results)
        
        return {
            'product_name': product_name,
            'brand': product_row['brand_english'],
            'category': product_row['category'],
            'total_mentions': len(all_text_data),
            'sentiment_summary': sentiment_summary,
            'platform_data': platform_data,
            'sentiment_details': sentiment_results[:10]  # Store only first 10 for space
        }
    
    def calculate_sentiment_summary(self, sentiment_results):
        """Calculate summary statistics from sentiment results"""
        if not sentiment_results:
            return {'positive': 0, 'negative': 0, 'neutral': 0, 'total': 0}
        
        final_sentiments = [result['final_sentiment'] for result in sentiment_results]
        total = len(final_sentiments)
        
        return {
            'positive': final_sentiments.count('positive'),
            'negative': final_sentiments.count('negative'), 
            'neutral': final_sentiments.count('neutral'),
            'total': total,
            'positive_ratio': final_sentiments.count('positive') / total if total > 0 else 0,
            'negative_ratio': final_sentiments.count('negative') / total if total > 0 else 0
        }

def process_product_batch(products_batch, collector):
    """Process a batch of products"""
    results = []
    
    for _, product in products_batch.iterrows():
        try:
            result = collector.collect_product_sentiment(product)
            results.append(result)
            
            # Rate limiting between products
            time.sleep(random.uniform(2, 5))
            
        except Exception as e:
            logger.error(f"Error processing product {product['product_name_english']}: {e}")
            continue
    
    return results

def main():
    """Main execution function"""
    print("🚀 Starting Masoutis Product Sentiment Analysis")
    
    # Load dataset
    try:
        df = pd.read_csv('masoutis_brochure_final_dataset.csv')
        print(f"📊 Loaded {len(df)} products")
    except FileNotFoundError:
        print("❌ masoutis_brochure_final_dataset.csv not found!")
        print("Please ensure the dataset file is in the same directory.")
        return
    
    # Initialize collector
    collector = SentimentCollector()
    
    # For demo, process only first 10 products
    # For full analysis, remove [:10]
    sample_df = df.head(10)  # DEMO: Remove this line for full analysis
    print(f"🔬 Demo mode: Processing {len(sample_df)} products")
    
    all_results = []
    batch_size = 5  # Small batch size to avoid rate limiting
    
    # Process in batches
    for i in range(0, len(sample_df), batch_size):
        batch = sample_df.iloc[i:i+batch_size]
        print(f"🔄 Processing batch {i//batch_size + 1}/{(len(sample_df)-1)//batch_size + 1}")
        
        batch_results = process_product_batch(batch, collector)
        all_results.extend(batch_results)
        
        # Longer pause between batches
        if i + batch_size < len(sample_df):
            print("⏸️  Pausing between batches to respect rate limits...")
            time.sleep(10)
    
    # Save results
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    results_filename = f'sentiment_analysis_results_{timestamp}.csv'
    
    if all_results:
        # Convert to DataFrame for easier analysis
        results_df = pd.DataFrame(all_results)
        
        # Add summary statistics
        results_df['positive_ratio'] = results_df['sentiment_summary'].apply(lambda x: x['positive_ratio'])
        results_df['total_mentions'] = results_df['sentiment_summary'].apply(lambda x: x['total'])
        
        results_df.to_csv(results_filename, index=False)
        
        # Display summary
        print("\n📊 SENTIMENT ANALYSIS SUMMARY")
        print("=" * 50)
        print(f"Total products analyzed: {len(results_df)}")
        print(f"Average positive sentiment: {results_df['positive_ratio'].mean():.2%}")
        print(f"Average mentions per product: {results_df['total_mentions'].mean():.1f}")
        
        # Top positive products
        top_positive = results_df.nlargest(3, 'positive_ratio')
        print(f"\n🎉 Most Positive Products:")
        for _, row in top_positive.iterrows():
            print(f"  • {row['product_name']} ({row['positive_ratio']:.1%} positive)")
        
        print(f"\n📄 Detailed results saved to: {results_filename}")
        
        # Create simple visualization if matplotlib is available
        try:
            import matplotlib.pyplot as plt
            
            # Sentiment distribution
            plt.figure(figsize=(12, 6))
            
            plt.subplot(1, 2, 1)
            sentiment_avg = results_df[['positive_ratio']].mean()
            plt.pie([sentiment_avg['positive_ratio'], 1-sentiment_avg['positive_ratio']], 
                   labels=['Positive', 'Negative/Neutral'], autopct='%1.1f%%')
            plt.title('Overall Sentiment Distribution')
            
            plt.subplot(1, 2, 2)
            plt.hist(results_df['positive_ratio'], bins=10, alpha=0.7)
            plt.xlabel('Positive Sentiment Ratio')
            plt.ylabel('Number of Products')
            plt.title('Distribution of Product Sentiments')
            
            viz_filename = f'sentiment_visualization_{timestamp}.png'
            plt.tight_layout()
            plt.savefig(viz_filename)
            print(f"📈 Visualization saved to: {viz_filename}")
            
        except ImportError:
            print("💡 Install matplotlib for visualizations: pip install matplotlib")
    
    else:
        print("❌ No results collected. Check the logs for errors.")
    
    print("\n🎉 Analysis complete!")
    print("\n💡 To analyze all products, remove the '.head(10)' limit in the code.")
    print("⚠️  Remember to respect platform rate limits and terms of service.")

if __name__ == "__main__":
    # Check required packages
    required_packages = ['pandas', 'requests', 'beautifulsoup4', 'textblob']
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            if package == 'beautifulsoup4':
                missing_packages.append('bs4')
            else:
                missing_packages.append(package)
    
    if missing_packages:
        print("❌ Missing required packages. Install with:")
        print(f"pip install {' '.join(missing_packages)}")
        print("\nOptional packages for enhanced functionality:")
        print("pip install nltk transformers snscrape psaw matplotlib")
        exit(1)
    
    main()