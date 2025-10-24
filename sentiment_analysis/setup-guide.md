# Quick Setup Guide - Sentiment Analysis & Social Media Scraping

## 🚀 Getting Started

### Step 1: Install Python Packages
```bash
# Essential packages (minimum required)
pip install pandas requests beautifulsoup4 textblob

# Enhanced sentiment analysis (recommended)
pip install nltk transformers torch

# Social media scraping (optional but powerful)
pip install snscrape psaw

# Visualization (optional)
pip install matplotlib seaborn plotly

# Or install all at once
pip install -r requirements.txt
```

### Step 2: Run the Script
```bash
python sentiment_scraper.py
```

The script will:
1. Load your corrected Masoutis dataset
2. Process first 10 products (demo mode)
3. Scrape sentiment from Amazon, Twitter, Reddit
4. Analyze sentiment using multiple methods
5. Generate results CSV and visualizations

---

## 📊 What You'll Get

### Output Files:
- `sentiment_analysis_results_YYYYMMDD_HHMMSS.csv` - Detailed results
- `sentiment_visualization_YYYYMMDD_HHMMSS.png` - Charts and graphs

### Analysis includes:
- **Amazon reviews** - Product ratings and written feedback
- **Twitter mentions** - Real-time social media sentiment  
- **Reddit discussions** - Community opinions and preferences
- **Multi-method sentiment** - TextBlob, VADER, RoBERTa combined

---

## 🔧 Configuration Options

### For Full Dataset Analysis:
Edit `sentiment_scraper.py` line ~450:
```python
# Change from:
sample_df = df.head(10)  # DEMO MODE

# To:
sample_df = df  # FULL ANALYSIS
```

### Adjust Scraping Limits:
```python
# In collect_product_sentiment method
max_per_platform = 50  # Increase for more data per platform
batch_size = 3         # Decrease to avoid rate limiting
```

### Platform Selection:
Comment out platforms you don't want:
```python
# Skip Twitter scraping
# twitter_data = self.twitter_scraper.scrape_tweets(...)

# Skip Reddit scraping  
# reddit_data = self.reddit_scraper.scrape_posts(...)
```

---

## 🛠️ Troubleshooting

### Common Issues:

#### 1. Rate Limiting / Blocked Requests
**Problem**: Getting 403/429 errors from Amazon/social sites
**Solution**: 
- Increase delays between requests
- Use proxy services 
- Reduce batch sizes
- Add random user agents

#### 2. Missing Dependencies
**Problem**: Import errors for transformers/nltk/snscrape
**Solution**:
```bash
pip install transformers torch nltk snscrape psaw
```

#### 3. Low Data Collection
**Problem**: Getting very few results
**Solution**:
- Check internet connection
- Verify search terms are in English
- Some Greek products may have limited global presence
- Focus on international brands (Nestle, Kellogg's, etc.)

#### 4. Memory Issues with Transformers
**Problem**: Out of memory errors with RoBERTa model
**Solution**:
```python
# Set TRANSFORMERS_AVAILABLE = False at top of script
# Or use CPU-only inference
```

---

## 🎯 Expected Results

### Sample Output:
```
📊 SENTIMENT ANALYSIS SUMMARY
==================================================
Total products analyzed: 10
Average positive sentiment: 67.3%
Average mentions per product: 23.4

🎉 Most Positive Products:
  • Nestle Fitness Dark Chocolate Cereals (89.2% positive)
  • Hellmann's Mayonnaise (85.7% positive) 
  • Barilla Penne Pasta (82.1% positive)
```

### Data Insights You'll Discover:
- Which products have strongest online buzz
- Platform-specific sentiment differences
- Brand reputation vs. actual customer sentiment
- Category performance (dairy vs. snacks vs. pasta)
- Price sensitivity correlations

---

## 🚀 Advanced Usage

### 1. Custom Search Terms
Add your own search terms in the dataset:
```python
df['custom_search_terms'] = df.apply(lambda row: [
    f"{row['brand_english']} Greece",
    f"{row['product_name_english']} review",
    f"Greek {row['category']}"
], axis=1)
```

### 2. Competitor Analysis
Compare with competitor products:
```python
competitors = ["Coca Cola", "Pepsi", "Sprite"]
for competitor in competitors:
    # Run sentiment analysis
    # Compare results
```

### 3. Real-time Monitoring
Set up scheduled runs:
```bash
# Linux/Mac - Run daily at 9 AM
echo "0 9 * * * /usr/bin/python3 /path/to/sentiment_scraper.py" | crontab -

# Windows - Use Task Scheduler
# Create task to run Python script daily
```

### 4. Web Dashboard
Create live dashboard with Streamlit:
```bash
# Install streamlit
pip install streamlit

# Create dashboard (see documentation for full code)
streamlit run dashboard.py
```

---

## 📈 Business Applications

### Inventory Decisions:
- Stock more of highly-sentiment products
- Reduce inventory for negative-sentiment items
- Identify emerging positive trends

### Marketing Strategy:
- Highlight positive aspects found in sentiment
- Address common complaints proactively  
- Target social media campaigns to high-engagement products

### Competitive Intelligence:
- Monitor competitor product sentiment
- Identify market gaps and opportunities
- Track brand reputation over time

---

## ⚖️ Legal & Ethical Considerations

### ✅ Best Practices:
- Respect robots.txt files
- Add delays between requests
- Don't overload servers
- Use data responsibly

### ⚠️ Important Notes:
- Public data scraping is generally legal
- Private data requires permission
- Terms of service may restrict scraping
- Consider using official APIs when available

### 🛡️ Rate Limiting:
The script includes built-in rate limiting:
- 2-5 second delays between products  
- 1 second delays between requests
- 10 second pauses between batches

---

## 🤝 Support & Community

### Getting Help:
1. Check the error logs first
2. Search for similar issues on GitHub/StackOverflow
3. Consider the documentation for each tool
4. Join relevant communities (Reddit r/webscraping, etc.)

### Contributing:
- Fork the code and improve it
- Share your results and insights
- Help others with similar projects
- Suggest new features or platforms

---

## 🎯 Next Steps

1. **Start Small**: Run demo with 10 products first
2. **Analyze Results**: Look for patterns and insights  
3. **Scale Gradually**: Increase to 50, then 100+ products
4. **Automate**: Set up scheduled runs for ongoing monitoring
5. **Expand**: Add more platforms, improve analysis
6. **Act**: Use insights for business decisions

Ready to discover what people really think about your products! 🎉

---

*Remember: This is a powerful tool for market research. Use the insights to make data-driven decisions about inventory, marketing, and customer satisfaction.*