#!/usr/bin/env python3
"""
Masoutis Product Sentiment Analysis - PRODUCTION VERSION
Real scraping from Google, YouTube, Skroutz.gr, e-fresh.gr
Optimized for Greek products with bilingual search
By Senior ML Engineer
"""

import pandas as pd
import requests
from bs4 import BeautifulSoup
import time
import random
import json
import glob
import logging
from datetime import datetime
from urllib.parse import quote, urlencode
import os
from dotenv import load_dotenv
from textblob import TextBlob
from deep_translator import GoogleTranslator

# Load environment variables
load_dotenv()

# Optional NLTK for VADER
try:
    from nltk.sentiment import SentimentIntensityAnalyzer
    import nltk
    nltk.download('vader_lexicon', quiet=True)
    VADER_AVAILABLE = True
except ImportError:
    print("⚠️  NLTK not available. Install with: pip install nltk")
    VADER_AVAILABLE = False

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('sentiment_scraper.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class SentimentAnalyzer:
    """Multi-method sentiment analysis - NO AUTH REQUIRED"""
    
    def __init__(self):
        self.sia = None
        if VADER_AVAILABLE:
            try:
                self.sia = SentimentIntensityAnalyzer()
                logger.info("✅ VADER sentiment analyzer loaded")
            except Exception as e:
                logger.warning(f"⚠️  VADER initialization failed: {e}")
    
    def analyze_textblob(self, text):
        """Sentiment analysis using TextBlob"""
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
    
    def comprehensive_analysis(self, text):
        """Combine all available sentiment analysis methods"""
        results = {}
        
        # TextBlob analysis
        textblob_result = self.analyze_textblob(text)
        results['textblob'] = textblob_result
        
        # VADER analysis
        if VADER_AVAILABLE and self.sia:
            vader_result = self.analyze_vader(text)
            results['vader'] = vader_result
        
        # Ensemble decision
        sentiments = []
        if 'textblob' in results:
            sentiments.append(results['textblob']['sentiment'])
        if 'vader' in results:
            sentiments.append(results['vader']['sentiment'])
        
        # Vote for final sentiment
        final_sentiment = max(set(sentiments), key=sentiments.count) if sentiments else 'neutral'
        
        results['final_sentiment'] = final_sentiment
        results['text_preview'] = text[:100]
        
        return results


class GoogleSearchScraper:
    """Google Search scraper using SerpAPI with multi-key rotation"""
    
    def __init__(self):
        # Load all available API keys
        self.api_keys = []
        for key_name in ['SERP_API_1', 'SERP_API_2']:
            key = os.getenv(key_name)
            if key:
                self.api_keys.append(key)
        
        self.current_key_index = 0
        self.base_url = "https://serpapi.com/search"
        
        if not self.api_keys:
            logger.warning("⚠️  No SERP_API keys found in .env file")
        else:
            logger.info(f"✅ Loaded {len(self.api_keys)} SerpAPI keys for rotation")
    
    def get_next_api_key(self):
        """Rotate to next API key"""
        if not self.api_keys:
            return None
        
        key = self.api_keys[self.current_key_index]
        self.current_key_index = (self.current_key_index + 1) % len(self.api_keys)
        return key
    
    def search(self, query, num_results=10, language='el', country='gr'):
        """Search Google for query and return results with API key rotation"""
        if not self.api_keys:
            logger.error("Cannot search: No SERP_API keys available")
            return []
        
        # Try all available keys
        for attempt in range(len(self.api_keys)):
            api_key = self.get_next_api_key()
            
            try:
                params = {
                    'q': query,
                    'api_key': api_key,
                    'num': num_results,
                    'hl': language,  # Language
                    'gl': country,   # Country
                    'engine': 'google'
                }
                
                logger.info(f"   [Key {self.current_key_index}/{len(self.api_keys)}] Searching: '{query[:50]}'")
                response = requests.get(self.base_url, params=params, timeout=10)
                
                if response.status_code == 429:
                    logger.warning(f"   ⚠️  API key {self.current_key_index} exhausted, rotating...")
                    continue
                
                if response.status_code != 200:
                    logger.error(f"   Google API error: {response.status_code}")
                    continue
                
                data = response.json()
                results = []
                
                # Extract organic results
                if 'organic_results' in data:
                    for result in data['organic_results'][:num_results]:
                        results.append({
                            'title': result.get('title', ''),
                            'snippet': result.get('snippet', ''),
                            'link': result.get('link', ''),
                            'source': 'Google Search'
                        })
                
                logger.info(f"   ✅ Found {len(results)} results")
                return results
                
            except Exception as e:
                logger.error(f"   Search error with key {self.current_key_index}: {e}")
                continue
        
        logger.error("   ❌ All API keys exhausted or failed")
        return []
    
    def multi_query_search(self, product_name, max_results=20):
        """Search with multiple Greek and English queries"""
        queries = [
            f"{product_name} review",
            f"{product_name} γνώμη",
            f"{product_name} σχόλια",
            f"{product_name} κριτική",
            f"{product_name} αξιολόγηση"
        ]
        
        all_results = []
        seen_snippets = set()
        
        for query in queries:
            results = self.search(query, num_results=5)
            
            # De-duplicate by snippet
            for result in results:
                snippet = result.get('snippet', '')
                if snippet and snippet not in seen_snippets:
                    seen_snippets.add(snippet)
                    all_results.append(result)
            
            time.sleep(1)  # Rate limiting
            
            if len(all_results) >= max_results:
                break
        
        return all_results[:max_results]


class YouTubeScraper:
    """YouTube comment scraper using official YouTube Data API v3 with multi-key rotation"""
    
    def __init__(self):
        # Load all available YouTube API keys
        self.api_keys = []
        for key_name in ['YOUTUBE_API_1', 'YOUTUBE_API_2']:
            key = os.getenv(key_name)
            if key:
                self.api_keys.append(key)
        
        self.current_key_index = 0
        self.base_url = "https://www.googleapis.com/youtube/v3"
        
        if not self.api_keys:
            logger.warning("⚠️  No YOUTUBE_API keys found in .env file")
        else:
            logger.info(f"✅ Loaded {len(self.api_keys)} YouTube API keys for rotation")
    
    def get_next_api_key(self):
        """Rotate to next API key"""
        if not self.api_keys:
            return None
        
        key = self.api_keys[self.current_key_index]
        self.current_key_index = (self.current_key_index + 1) % len(self.api_keys)
        return key
    
    def search_videos(self, query, max_results=5):
        """Search for videos related to product with API key rotation"""
        if not self.api_keys:
            return []
        
        # Try all available keys
        for attempt in range(len(self.api_keys)):
            api_key = self.get_next_api_key()
            
            try:
                params = {
                    'part': 'snippet',
                    'q': query,
                    'key': api_key,
                    'maxResults': max_results,
                    'type': 'video',
                    'order': 'relevance'
                }
                
                url = f"{self.base_url}/search"
                logger.info(f"   [YT Key {self.current_key_index}/{len(self.api_keys)}] Searching: '{query[:50]}'")
                response = requests.get(url, params=params, timeout=10)
                
                if response.status_code == 403:
                    logger.warning(f"   ⚠️  YouTube API key {self.current_key_index} quota exceeded, rotating...")
                    continue
                
                if response.status_code != 200:
                    logger.error(f"   YouTube API error: {response.status_code}")
                    continue
                
                data = response.json()
                video_ids = []
                
                if 'items' in data:
                    for item in data['items']:
                        video_id = item.get('id', {}).get('videoId')
                        if video_id:
                            video_ids.append(video_id)
                
                return video_ids
                
            except Exception as e:
                logger.error(f"   YouTube search error with key {self.current_key_index}: {e}")
                continue
        
        logger.warning("   ⚠️  All YouTube API keys exhausted")
        return []
    
    def get_video_comments(self, video_id, max_comments=20):
        """Get comments from a specific video with API key rotation"""
        if not self.api_keys:
            return []
        
        # Try all available keys
        for attempt in range(len(self.api_keys)):
            api_key = self.get_next_api_key()
            
            try:
                params = {
                    'part': 'snippet',
                    'videoId': video_id,
                    'key': api_key,
                    'maxResults': max_comments,
                    'order': 'relevance',
                    'textFormat': 'plainText'
                }
                
                url = f"{self.base_url}/commentThreads"
                response = requests.get(url, params=params, timeout=10)
                
                if response.status_code == 403:
                    logger.warning(f"   ⚠️  YouTube API key quota exceeded, rotating...")
                    continue
                
                if response.status_code != 200:
                    return []
                
                data = response.json()
                comments = []
                
                if 'items' in data:
                    for item in data['items']:
                        comment_text = item.get('snippet', {}).get('topLevelComment', {}).get('snippet', {}).get('textDisplay', '')
                        if comment_text:
                            comments.append({
                                'text': comment_text,
                                'source': 'YouTube',
                                'video_id': video_id
                            })
                
                return comments
                
            except Exception as e:
                logger.error(f"   YouTube comments error: {e}")
                continue
        
        return []
    
    def scrape_product_comments(self, product_name, max_comments=30):
        """Search for product videos and get comments"""
        # Search in both Greek and English
        queries = [
            product_name,
            f"{product_name} review",
            f"{product_name} αξιολόγηση"
        ]
        
        all_comments = []
        
        for query in queries:
            video_ids = self.search_videos(query, max_results=3)
            
            for video_id in video_ids:
                comments = self.get_video_comments(video_id, max_comments=10)
                all_comments.extend(comments)
                time.sleep(0.5)  # Rate limiting
                
                if len(all_comments) >= max_comments:
                    break
            
            if len(all_comments) >= max_comments:
                break
            
            time.sleep(1)
        
        logger.info(f"   ✅ Found {len(all_comments)} YouTube comments")
        return all_comments[:max_comments]


class SkroutzScraper:
    """Skroutz.gr scraper for Greek product reviews"""
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept-Language': 'el-GR,el;q=0.9,en;q=0.8',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
    
    def search_product(self, product_name):
        """Search for product on Skroutz"""
        try:
            search_url = f"https://www.skroutz.gr/search?keyphrase={quote(product_name)}"
            logger.info(f"   🛒 Skroutz searching: '{product_name}'")
            
            response = requests.get(search_url, headers=self.headers, timeout=10)
            
            if response.status_code != 200:
                logger.warning(f"Skroutz returned status {response.status_code}")
                return []
            
            soup = BeautifulSoup(response.content, 'html.parser')
            reviews = []
            
            # Try to extract product reviews/ratings
            # Note: Skroutz structure may change, this is a basic implementation
            review_elements = soup.find_all('div', class_='review-body')
            
            for element in review_elements[:10]:
                text = element.get_text(strip=True)
                if text:
                    reviews.append({
                        'text': text,
                        'source': 'Skroutz.gr'
                    })
            
            # Also extract snippets from product descriptions
            snippets = soup.find_all('p', class_='product-description')
            for snippet in snippets[:5]:
                text = snippet.get_text(strip=True)
                if text and len(text) > 20:
                    reviews.append({
                        'text': text,
                        'source': 'Skroutz.gr (description)'
                    })
            
            logger.info(f"   ✅ Found {len(reviews)} Skroutz results")
            return reviews
            
        except Exception as e:
            logger.error(f"Skroutz scraping error: {e}")
            return []


class EFreshScraper:
    """e-fresh.gr scraper for Greek supermarket reviews"""
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept-Language': 'el-GR,el;q=0.9,en;q=0.8'
        }
    
    def search_product(self, product_name):
        """Search for product on e-fresh"""
        try:
            search_url = f"https://www.e-fresh.gr/search?q={quote(product_name)}"
            logger.info(f"   🥗 e-fresh searching: '{product_name}'")
            
            response = requests.get(search_url, headers=self.headers, timeout=10)
            
            if response.status_code != 200:
                logger.warning(f"e-fresh returned status {response.status_code}")
                return []
            
            soup = BeautifulSoup(response.content, 'html.parser')
            reviews = []
            
            # Extract product information and descriptions
            product_elements = soup.find_all('div', class_='product-item')
            
            for element in product_elements[:5]:
                description = element.find('div', class_='product-description')
                if description:
                    text = description.get_text(strip=True)
                    if text and len(text) > 20:
                        reviews.append({
                            'text': text,
                            'source': 'e-fresh.gr'
                        })
            
            logger.info(f"   ✅ Found {len(reviews)} e-fresh results")
            return reviews
            
        except Exception as e:
            logger.error(f"e-fresh scraping error: {e}")
            return []


class TextTranslator:
    """Translate Greek text to English for sentiment analysis"""
    
    def __init__(self):
        try:
            self.translator = GoogleTranslator(source='el', target='en')
            logger.info("✅ Translator initialized")
        except Exception as e:
            logger.warning(f"⚠️  Translator initialization failed: {e}")
            self.translator = None
    
    def translate(self, text):
        """Translate Greek text to English"""
        if not self.translator or not text:
            return text
        
        try:
            # Detect if text contains Greek characters
            if any(ord(char) > 880 and ord(char) < 1023 for char in text):
                translated = self.translator.translate(text)
                return translated
            return text
        except Exception as e:
            logger.warning(f"Translation failed: {e}")
            return text


class ProductSentimentCollector:
    """Main class to collect and analyze product sentiment from multiple sources"""
    
    def __init__(self):
        self.sentiment_analyzer = SentimentAnalyzer()
        self.google_scraper = GoogleSearchScraper()
        self.youtube_scraper = YouTubeScraper()
        self.skroutz_scraper = SkroutzScraper()
        self.efresh_scraper = EFreshScraper()
        self.translator = TextTranslator()
        
        logger.info("✅ Product Sentiment Collector initialized")
    
    def collect_all_sources(self, product_name, max_per_source=15):
        """Collect data from all sources"""
        all_data = []
        
        # 1. Google Search (snippets and reviews)
        try:
            google_results = self.google_scraper.multi_query_search(product_name, max_results=max_per_source)
            for result in google_results:
                snippet = result.get('snippet', '')
                if snippet:
                    all_data.append({
                        'text': snippet,
                        'source': result.get('source', 'Google'),
                        'original_language': 'mixed'
                    })
            time.sleep(1)
        except Exception as e:
            logger.error(f"Google collection failed: {e}")
        
        # 2. YouTube Comments
        try:
            youtube_comments = self.youtube_scraper.scrape_product_comments(product_name, max_comments=max_per_source)
            all_data.extend(youtube_comments)
            time.sleep(1)
        except Exception as e:
            logger.error(f"YouTube collection failed: {e}")
        
        # 3. Skroutz.gr
        try:
            skroutz_reviews = self.skroutz_scraper.search_product(product_name)
            all_data.extend(skroutz_reviews)
            time.sleep(2)  # Be gentle with Skroutz
        except Exception as e:
            logger.error(f"Skroutz collection failed: {e}")
        
        # 4. e-fresh.gr
        try:
            efresh_reviews = self.efresh_scraper.search_product(product_name)
            all_data.extend(efresh_reviews)
            time.sleep(2)  # Be gentle with e-fresh
        except Exception as e:
            logger.error(f"e-fresh collection failed: {e}")
        
        return all_data
    
    def clean_and_deduplicate(self, data):
        """Clean and de-duplicate text data"""
        seen_texts = set()
        cleaned_data = []
        
        for item in data:
            text = item.get('text', '').strip()
            
            # Skip empty or very short texts
            if not text or len(text) < 10:
                continue
            
            # De-duplicate
            text_lower = text.lower()
            if text_lower in seen_texts:
                continue
            
            seen_texts.add(text_lower)
            cleaned_data.append(item)
        
        return cleaned_data
    
    def translate_and_analyze(self, data):
        """Translate Greek text and perform sentiment analysis"""
        results = []
        
        for item in data:
            text = item.get('text', '')
            
            # Translate if needed
            translated_text = self.translator.translate(text)
            
            # Perform sentiment analysis
            
            sentiment = self.sentiment_analyzer.comprehensive_analysis(translated_text)
            
            results.append({
                'original_text': text[:200],  # Store preview
                'translated_text': translated_text[:200],
                'source': item.get('source', 'Unknown'),
                'sentiment': sentiment
            })
        
        return results
    
    def collect_product_sentiment(self, product_row):
        """Main method to collect sentiment for a product"""
        product_name = product_row.get('searchable_name', '')
        
        if not product_name:
            logger.warning("No searchable_name found for product")
            return self._empty_result(product_row)
        
        logger.info(f"\n{'='*60}")
        logger.info(f"📊 Analyzing: {product_name}")
        logger.info(f"{'='*60}")
        
        # Collect from all sources
        logger.info("📡 Collecting data from multiple sources...")
        raw_data = self.collect_all_sources(product_name, max_per_source=15)
        
        if not raw_data:
            logger.warning(f"⚠️  No data collected for {product_name}")
            return self._empty_result(product_row, product_name)
        
        logger.info(f"✅ Collected {len(raw_data)} total items")
        
        # Clean and de-duplicate
        logger.info("🧹 Cleaning and de-duplicating...")
        cleaned_data = self.clean_and_deduplicate(raw_data)
        logger.info(f"✅ {len(cleaned_data)} unique items after cleaning")
        
        # Translate and analyze
        logger.info("🔍 Translating and analyzing sentiment...")
        sentiment_results = self.translate_and_analyze(cleaned_data)
        
        # Calculate summary
        sentiment_summary = self.calculate_sentiment_summary(sentiment_results)
        
        # Source breakdown
        source_breakdown = {}
        for item in sentiment_results:
            source = item['source']
            source_breakdown[source] = source_breakdown.get(source, 0) + 1
        
        logger.info(f"✅ Analysis complete!")
        logger.info(f"   📈 Sentiment: {sentiment_summary['positive']}/{sentiment_summary['total']} positive ({sentiment_summary['positive_ratio']:.1%})")
        logger.info(f"   📊 Sources: {source_breakdown}")
        
        return {
            'product_name': product_name,
            'brand': product_row.get('brand_english', 'Unknown'),
            'category': product_row.get('category', 'Unknown'),
            'price': product_row.get('price_numeric', 0),
            'total_mentions': len(sentiment_results),
            'sentiment_summary': sentiment_summary,
            'source_breakdown': source_breakdown,
            'sentiment_details': sentiment_results[:10]  # Store first 10
        }
    
    def _empty_result(self, product_row, product_name='Unknown'):
        """Return empty result structure"""
        return {
            'product_name': product_name,
            'brand': product_row.get('brand_english', 'Unknown'),
            'category': product_row.get('category', 'Unknown'),
            'price': product_row.get('price_numeric', 0),
            'total_mentions': 0,
            'sentiment_summary': {
                'positive': 0, 'negative': 0, 'neutral': 0, 'total': 0,
                'positive_ratio': 0, 'negative_ratio': 0, 'neutral_ratio': 0
            },
            'source_breakdown': {},
            'sentiment_details': []
        }
    
    def calculate_sentiment_summary(self, sentiment_results):
        """Calculate summary statistics"""
        if not sentiment_results:
            return {
                'positive': 0, 'negative': 0, 'neutral': 0, 'total': 0,
                'positive_ratio': 0, 'negative_ratio': 0, 'neutral_ratio': 0
            }
        
        sentiments = [r['sentiment']['final_sentiment'] for r in sentiment_results]
        total = len(sentiments)
        
        pos_count = sentiments.count('positive')
        neg_count = sentiments.count('negative')
        neu_count = sentiments.count('neutral')
        
        return {
            'positive': pos_count,
            'negative': neg_count,
            'neutral': neu_count,
            'total': total,
            'positive_ratio': pos_count / total if total > 0 else 0,
            'negative_ratio': neg_count / total if total > 0 else 0,
            'neutral_ratio': neu_count / total if total > 0 else 0
        }


def create_visualization(results_df, timestamp):
    """Create comprehensive visualizations"""
    try:
        import matplotlib.pyplot as plt
        import seaborn as sns
        
        plt.style.use('seaborn-v0_8-darkgrid')
        fig = plt.figure(figsize=(18, 12))
        
        # 1. Overall sentiment pie chart
        ax1 = plt.subplot(2, 4, 1)
        sentiment_totals = {
            'Positive': results_df['sentiment_summary'].apply(lambda x: x['positive']).sum(),
            'Negative': results_df['sentiment_summary'].apply(lambda x: x['negative']).sum(),
            'Neutral': results_df['sentiment_summary'].apply(lambda x: x['neutral']).sum()
        }
        colors = ['#2ecc71', '#e74c3c', '#95a5a6']
        ax1.pie(sentiment_totals.values(), labels=sentiment_totals.keys(), 
               autopct='%1.1f%%', colors=colors, startangle=90)
        ax1.set_title('Overall Sentiment', fontsize=12, fontweight='bold')
        
        # 2. Sentiment distribution
        ax2 = plt.subplot(2, 4, 2)
        positive_ratios = results_df['positive_ratio'].values
        ax2.hist(positive_ratios, bins=15, alpha=0.7, color='#3498db', edgecolor='black')
        ax2.axvline(positive_ratios.mean(), color='red', linestyle='--', linewidth=2)
        ax2.set_xlabel('Positive Ratio')
        ax2.set_ylabel('Products')
        ax2.set_title('Sentiment Distribution', fontsize=12, fontweight='bold')
        ax2.grid(True, alpha=0.3)
        
        # 3. Top positive products
        ax3 = plt.subplot(2, 4, 3)
        top_positive = results_df.nlargest(8, 'positive_ratio')[['product_name', 'positive_ratio']]
        top_positive = top_positive.sort_values('positive_ratio')
        labels = [name[:25] + '...' if len(name) > 25 else name for name in top_positive['product_name']]
        y_pos = range(len(top_positive))
        ax3.barh(y_pos, top_positive['positive_ratio'], color='#2ecc71', alpha=0.8)
        ax3.set_yticks(y_pos)
        ax3.set_yticklabels(labels, fontsize=7)
        ax3.set_xlabel('Positive Ratio')
        ax3.set_title('Top Positive Products', fontsize=12, fontweight='bold')
        ax3.grid(True, alpha=0.3, axis='x')
        
        # 4. Category sentiment
        ax4 = plt.subplot(2, 4, 4)
        category_sentiment = results_df.groupby('category')['positive_ratio'].mean().sort_values(ascending=False).head(8)
        x_pos = range(len(category_sentiment))
        ax4.bar(x_pos, category_sentiment.values, color='#9b59b6', alpha=0.8)
        ax4.set_xticks(x_pos)
        ax4.set_xticklabels(category_sentiment.index, rotation=45, ha='right', fontsize=8)
        ax4.set_ylabel('Avg Positive Ratio')
        ax4.set_title('Sentiment by Category', fontsize=12, fontweight='bold')
        ax4.grid(True, alpha=0.3, axis='y')
        
        # 5. Price vs Sentiment
        ax5 = plt.subplot(2, 4, 5)
        scatter = ax5.scatter(results_df['price'], results_df['positive_ratio'],
                            s=results_df['total_mentions']*5, alpha=0.6,
                            c=results_df['positive_ratio'], cmap='RdYlGn',
                            edgecolors='black', linewidth=0.5)
        ax5.set_xlabel('Price (€)')
        ax5.set_ylabel('Positive Ratio')
        ax5.set_title('Price vs Sentiment', fontsize=12, fontweight='bold')
        ax5.grid(True, alpha=0.3)
        plt.colorbar(scatter, ax=ax5)
        
        # 6. Source distribution
        ax6 = plt.subplot(2, 4, 6)
        all_sources = {}
        for sources in results_df['source_breakdown']:
            for source, count in sources.items():
                all_sources[source] = all_sources.get(source, 0) + count
        
        if all_sources:
            ax6.bar(range(len(all_sources)), list(all_sources.values()), color='#e67e22', alpha=0.8)
            ax6.set_xticks(range(len(all_sources)))
            ax6.set_xticklabels(list(all_sources.keys()), rotation=45, ha='right', fontsize=8)
            ax6.set_ylabel('Count')
            ax6.set_title('Data Sources', fontsize=12, fontweight='bold')
            ax6.grid(True, alpha=0.3, axis='y')
        
        # 7. Mentions distribution
        ax7 = plt.subplot(2, 4, 7)
        ax7.hist(results_df['total_mentions'], bins=15, alpha=0.7, color='#16a085', edgecolor='black')
        ax7.axvline(results_df['total_mentions'].mean(), color='red', linestyle='--', linewidth=2)
        ax7.set_xlabel('Total Mentions')
        ax7.set_ylabel('Products')
        ax7.set_title('Mentions Distribution', fontsize=12, fontweight='bold')
        ax7.grid(True, alpha=0.3)
        
        # 8. Stats summary
        ax8 = plt.subplot(2, 4, 8)
        ax8.axis('off')
        
        stats = f"""
📊 ANALYSIS SUMMARY
{'='*35}

Products Analyzed: {len(results_df)}
Total Mentions: {results_df['total_mentions'].sum()}

Avg Positive: {results_df['positive_ratio'].mean():.1%}
Avg Negative: {results_df['sentiment_summary'].apply(lambda x: x['negative_ratio']).mean():.1%}
Avg Neutral: {results_df['sentiment_summary'].apply(lambda x: x['neutral_ratio']).mean():.1%}

Top Category: {category_sentiment.index[0] if len(category_sentiment) > 0 else 'N/A'}
Avg Mentions: {results_df['total_mentions'].mean():.1f}

Price Range: €{results_df['price'].min():.2f} - €{results_df['price'].max():.2f}
        """
        
        ax8.text(0.1, 0.5, stats, fontsize=10, family='monospace',
                verticalalignment='center',
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        
        plt.suptitle('Masoutis Product Sentiment Analysis - Real Data Dashboard',
                    fontsize=14, fontweight='bold', y=0.995)
        plt.tight_layout()
        
        viz_filename = f'sentiment_visualization_{timestamp}.png'
        plt.savefig(viz_filename, dpi=300, bbox_inches='tight')
        logger.info(f"📈 Visualization saved: {viz_filename}")
        plt.close()
        
        return viz_filename
        
    except Exception as e:
        logger.error(f"Visualization failed: {e}")
        return None


def save_checkpoint(results, checkpoint_file='sentiment_checkpoint.json'):
    """Save progress checkpoint"""
    try:
        with open(checkpoint_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        logger.info(f"💾 Checkpoint saved: {len(results)} products")
    except Exception as e:
        logger.error(f"Failed to save checkpoint: {e}")


def load_checkpoint(checkpoint_file='sentiment_checkpoint.json'):
    """Load progress checkpoint"""
    try:
        if os.path.exists(checkpoint_file):
            with open(checkpoint_file, 'r', encoding='utf-8') as f:
                results = json.load(f)
            logger.info(f"📂 Loaded checkpoint: {len(results)} products")
            return results
    except Exception as e:
        logger.error(f"Failed to load checkpoint: {e}")
    return []


def main():
    """Main execution function with checkpoint system"""
    print("\n" + "="*70)
    print("🚀 Masoutis Product Sentiment Analysis - PRODUCTION VERSION")
    print("   Multi-API rotation + Checkpoint system")
    print("="*70 + "\n")
    
    # Check API keys
    serp_keys = sum(1 for k in ['SERP_API_1', 'SERP_API_2'] if os.getenv(k))
    youtube_keys = sum(1 for k in ['YOUTUBE_API_1', 'YOUTUBE_API_2'] if os.getenv(k))
    
    print(f"🔑 API Keys Loaded:")
    print(f"   - SerpAPI: {serp_keys} keys")
    print(f"   - YouTube: {youtube_keys} keys\n")
    
    if serp_keys == 0:
        print("⚠️  WARNING: No SERP_API keys found!")
    if youtube_keys == 0:
        print("⚠️  WARNING: No YOUTUBE_API keys found!")
    
    # Load dataset
    try:
        df = pd.read_csv('masoutis_brochure_final_dataset.csv')
        print(f"✅ Loaded {len(df)} products from dataset\n")
    except Exception as e:
        print(f"❌ Error loading dataset: {e}")
        return
    
    # Check for existing completed results
    import glob
    existing_results = glob.glob('sentiment_analysis_REAL_*.csv')
    if existing_results:
        latest_result = max(existing_results, key=os.path.getctime)
        try:
            existing_df = pd.read_csv(latest_result)
            if len(existing_df) >= len(df):
                print(f"⚠️  WARNING: Found existing complete analysis!")
                print(f"   File: {latest_result}")
                print(f"   Products: {len(existing_df)}/{len(df)}")
                print(f"\n❓ This will reprocess all products and may exhaust API quotas.")
                response = input("   Continue anyway? (yes/no): ").strip().lower()
                if response not in ['yes', 'y']:
                    print("\n✅ Aborted. Use existing results instead.")
                    print(f"   Results file: {latest_result}\n")
                    return
                print("\n⚠️  Proceeding with fresh analysis...\n")
        except Exception as e:
            print(f"⚠️  Could not read existing results: {e}")
    
    # Check for existing checkpoint
    checkpoint_file = 'sentiment_checkpoint.json'
    all_results = load_checkpoint(checkpoint_file)
    processed_products = set()
    
    if all_results:
        processed_products = {r['product_name'] for r in all_results}
        print(f"� Resuming from checkpoint: {len(all_results)} products already processed")
        print(f"   Starting from product #{len(all_results) + 1}\n")
    
    # Initialize collector
    print("📦 Initializing scrapers and analyzers...\n")
    collector = ProductSentimentCollector()
    
    # Force resume from row 57 (index 56)
    start_row = 56
    print(f"🔄 Processing products from row {start_row+1} to {len(df)}\n")

    for i, (idx, product) in enumerate(df.iterrows(), 1):
        if i <= start_row:
            continue
        product_name = product.get('searchable_name', f'Product {i}')
        # Skip if already processed (for checkpoint recovery)
        if product_name in processed_products:
            continue
        print(f"\n[{i}/{len(df)}] Processing: {product_name[:50]}...")
        try:
            result = collector.collect_product_sentiment(product)
            all_results.append(result)
            # Save checkpoint every 5 products
            if len(all_results) % 5 == 0:
                save_checkpoint(all_results, checkpoint_file)
                print(f"\n💾 Progress saved: {len(all_results)}/{len(df)} products")
            # Rate limiting between products
            time.sleep(random.uniform(3, 5))
        except KeyboardInterrupt:
            print("\n\n⚠️  Interrupted by user!")
            save_checkpoint(all_results, checkpoint_file)
            print(f"💾 Progress saved: {len(all_results)} products")
            print("\n❓ Resume later by running the script again.")
            return
        except Exception as e:
            logger.error(f"❌ Failed: {e}")
            # Save checkpoint on error too
            save_checkpoint(all_results, checkpoint_file)
            continue
    
    # Final save
    save_checkpoint(all_results, checkpoint_file)
    
    # Save results
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    results_filename = f'sentiment_analysis_REAL_{timestamp}.csv'
    
    if all_results:
        results_df = pd.DataFrame(all_results)
        
        # Extract metrics
        results_df['positive_ratio'] = results_df['sentiment_summary'].apply(
            lambda x: x.get('positive_ratio', 0))
        results_df['negative_ratio'] = results_df['sentiment_summary'].apply(
            lambda x: x.get('negative_ratio', 0))
        
        results_df.to_csv(results_filename, index=False)
        
        # Display summary
        print("\n" + "="*70)
        print("📊 ANALYSIS COMPLETE")
        print("="*70)
        print(f"Products analyzed: {len(results_df)}")
        print(f"Total mentions: {results_df['total_mentions'].sum()}")
        print(f"\nOverall Sentiment:")
        print(f"  ✅ Positive: {results_df['positive_ratio'].mean():.1%}")
        print(f"  ❌ Negative: {results_df['negative_ratio'].mean():.1%}")
        print(f"\n📄 Results: {results_filename}")
        
        # Create visualization
        print("\n🎨 Creating visualization...")
        create_visualization(results_df, timestamp)
        
        print("\n✅ ALL DONE - Full dataset analyzed!")
        
        # Clean up checkpoint file after successful completion
        if os.path.exists(checkpoint_file):
            os.remove(checkpoint_file)
            print(f"🗑️  Checkpoint file removed (analysis complete)")
        
    else:
        print("\n❌ No results collected")
    
    print()


if __name__ == "__main__":
    # Check dependencies
    required = ['pandas', 'requests', 'bs4', 'textblob', 'dotenv', 'deep_translator']
    missing = []
    
    for pkg in required:
        try:
            __import__(pkg)
        except ImportError:
            missing.append(pkg)
    
    if missing:
        print(f"\n❌ Missing packages: {missing}")
        print("Install with: pip install python-dotenv deep-translator")
        exit(1)
    
    main()
