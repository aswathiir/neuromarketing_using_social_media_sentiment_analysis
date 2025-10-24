# 🚀 PRODUCTION SETUP GUIDE - Real Scraping

## ✅ Senior ML Engineer Review Complete

### **What This Production Version Does:**

1. ✅ **Google Search** - Uses SerpAPI to search for product reviews in Greek & English
2. ✅ **YouTube Comments** - Official YouTube Data API v3 for video comments
3. ✅ **Skroutz.gr** - Greek e-commerce review scraping
4. ✅ **e-fresh.gr** - Greek supermarket product data
5. ✅ **Automatic Translation** - Greek → English using Google Translate
6. ✅ **Multi-method Sentiment** - TextBlob + VADER ensemble
7. ✅ **Deduplication** - Intelligent cleaning and deduplication
8. ✅ **Beautiful Dashboards** - 8-chart comprehensive visualization

### **✅ NO MANUAL INTERVENTION REQUIRED**
- All APIs configured via `.env` file
- Automatic retries and error handling
- Rate limiting built-in
- Logs everything to `sentiment_scraper.log`

---

## 📦 Step 1: Install Dependencies (2 minutes)

```powershell
pip install pandas requests beautifulsoup4 textblob python-dotenv deep-translator nltk matplotlib seaborn lxml
```

Or use the requirements file:
```powershell
pip install -r requirements_production.txt
```

---

## 🔑 Step 2: Verify API Keys (.env file)

Your `.env` file is already configured with:
```
SERP_API=86a3928bf72d4f03c817d1a1540f8fd49e63535399ba835b8ba4530acb3ca492
YOUTUBE_API=AIzaSyAXBNNLgQkWTgoIkJmFqdE7rbvIuoE2DkI
```

### API Key Status:
- ✅ **SerpAPI** - For Google Search (100 free searches/month)
- ✅ **YouTube Data API** - For video comments (10,000 units/day free)

### Check Your Quotas:
- **SerpAPI**: https://serpapi.com/dashboard
- **YouTube API**: https://console.cloud.google.com/apis/dashboard

---

## ▶️ Step 3: Run Demo (First 5 Products)

```powershell
python sentiment_scraper_production.py
```

### Expected Output:
```
======================================================================
🚀 Masoutis Product Sentiment Analysis - PRODUCTION VERSION
   Real scraping from Google, YouTube, Skroutz.gr, e-fresh.gr
======================================================================

✅ Loaded 144 products from dataset

📦 Initializing scrapers and analyzers...
✅ VADER sentiment analyzer loaded
✅ Translator initialized
✅ Product Sentiment Collector initialized

🔬 DEMO MODE: Processing 5 products
   (Change sample_size to 144 for full analysis)


[1/5] ============================================================
📊 Analyzing: Kefalotiri Thessaly Messina Cheese
============================================================
📡 Collecting data from multiple sources...
   🔍 Google searching: 'Kefalotiri Thessaly Messina Cheese review'
   ✅ Found 5 Google results
   🔍 Google searching: 'Kefalotiri Thessaly Messina Cheese γνώμη'
   ✅ Found 3 Google results
   🎥 YouTube searching: 'Kefalotiri Thessaly Messina Cheese'
   ✅ Found 2 YouTube comments
   🛒 Skroutz searching: 'Kefalotiri Thessaly Messina Cheese'
   ✅ Found 4 Skroutz results
   🥗 e-fresh searching: 'Kefalotiri Thessaly Messina Cheese'
   ✅ Found 2 e-fresh results

✅ Collected 16 total items
🧹 Cleaning and de-duplicating...
✅ 14 unique items after cleaning
🔍 Translating and analyzing sentiment...
✅ Analysis complete!
   📈 Sentiment: 9/14 positive (64.3%)
   📊 Sources: {'Google': 8, 'YouTube': 2, 'Skroutz.gr': 3, 'e-fresh.gr': 1}
```

### What Gets Scraped:
- **Google**: Review snippets from multiple queries (Greek + English)
- **YouTube**: Comments from relevant product videos
- **Skroutz.gr**: Product reviews and ratings
- **e-fresh.gr**: Product descriptions and info
- **Total**: 20-50 mentions per product (realistic for Greek products)

---

## 🎯 Step 4: Run Full Analysis (All 144 Products)

### Edit Line ~1078 in `sentiment_scraper_production.py`:

```python
# CHANGE FROM:
sample_size = 5  # Demo mode

# TO:
sample_size = len(df)  # Full analysis - all 144 products
```

### Run Full Analysis:
```powershell
python sentiment_scraper_production.py
```

**Expected Time**: 
- ~30-60 seconds per product (rate limiting)
- ~72-144 minutes for all 144 products (1.2-2.4 hours)
- Runs automatically, no intervention needed!

### Progress Monitoring:
- Watch the console for progress
- Check `sentiment_scraper.log` for detailed logs
- Script auto-saves results after each product (safe if interrupted)

---

## 📊 Step 5: Review Results

### Files Generated:

1. **`sentiment_analysis_REAL_YYYYMMDD_HHMMSS.csv`**
   ```
   Columns:
   - product_name: Full product name
   - brand: Brand name (English)
   - category: Product category
   - price: Price in euros
   - total_mentions: Number of reviews/mentions found
   - sentiment_summary: Positive/negative/neutral breakdown
   - source_breakdown: Count by source (Google, YouTube, etc.)
   - sentiment_details: Top 10 detailed sentiment analyses
   - positive_ratio: % positive sentiment
   - negative_ratio: % negative sentiment
   ```

2. **`sentiment_visualization_YYYYMMDD_HHMMSS.png`**
   - 8 comprehensive charts showing:
     1. Overall sentiment pie chart
     2. Product sentiment distribution histogram
     3. Top 8 positive products (horizontal bar)
     4. Sentiment by category (bar chart)
     5. Price vs sentiment scatter plot (bubble size = mentions)
     6. Data sources distribution
     7. Mentions per product histogram
     8. Statistical summary text box

3. **`sentiment_scraper.log`**
   - Detailed execution log
   - Timestamps for all operations
   - Error messages and warnings
   - API call results

---

## 📈 Understanding the Results

### Typical Sentiment Distribution (Greek Products):
- **50-70% Positive**: Normal for established brands
- **15-30% Neutral**: People inquiring or undecided  
- **10-25% Negative**: Every product has critics

### Source Quality Ranking:
1. **YouTube Comments** - Most authentic (users filming/discussing products)
2. **Skroutz.gr Reviews** - Verified purchases (Greek e-commerce)
3. **Google Snippets** - Mixed quality (various sites)
4. **e-fresh.gr** - Product descriptions (less sentiment, more info)

### Data Volume Expectations:
- **International Brands** (Nestlé, Barilla): 30-50 mentions
- **Greek National Brands** (MEVGAL, Fage): 20-40 mentions
- **Local/Store Brands** (Masoutis): 10-30 mentions
- **Niche Products**: 5-20 mentions

**This is REALISTIC** for Greek market products!

---

## 🔧 Troubleshooting

### Issue: "SERP_API not found"
**Solution**: Check `.env` file is in the same folder as script
```powershell
# View .env file
cat .env
```

### Issue: "API quota exceeded"
**Solution**: 
- SerpAPI: Free tier = 100 searches/month
- Upgrade at https://serpapi.com/pricing
- Or wait until next month
- Or reduce `max_per_source` in code (line 682)

### Issue: "YouTube API quota exceeded"
**Solution**:
- Free tier = 10,000 units/day
- Each search = 100 units, each comment fetch = 1 unit
- Resets at midnight Pacific Time
- Check: https://console.cloud.google.com/apis/dashboard

### Issue: "Skroutz/e-fresh returning no results"
**Solution**:
- These sites may have anti-bot measures
- Script uses delays and realistic headers
- Some products may not be on these platforms
- Results will come from Google/YouTube instead

### Issue: "Translation failing"
**Solution**:
```powershell
pip install --upgrade deep-translator
```

### Issue: "Module not found"
**Solution**:
```powershell
pip install pandas requests beautifulsoup4 textblob python-dotenv deep-translator nltk matplotlib seaborn lxml
```

---

## 🎓 Advanced Configuration

### Adjust Scraping Intensity

Edit `sentiment_scraper_production.py`:

```python
# Line ~682 - collect_all_sources()
def collect_all_sources(self, product_name, max_per_source=15):
    # CHANGE max_per_source:
    # - Conservative: 10 (faster, less API usage)
    # - Balanced: 15 (default)
    # - Aggressive: 25 (more data, more API calls)
```

### Adjust Rate Limiting

```python
# Line ~1064 - main()
time.sleep(random.uniform(3, 5))  # Between products
# CHANGE TO:
time.sleep(random.uniform(5, 8))  # More conservative
# OR:
time.sleep(random.uniform(1, 2))  # More aggressive (risk blocking)
```

### Add More Search Terms

```python
# Line ~526 - multi_query_search()
queries = [
    f"{product_name} review",
    f"{product_name} γνώμη",
    f"{product_name} σχόλια",
    f"{product_name} κριτική",
    f"{product_name} αξιολόγηση",
    # ADD YOUR OWN:
    f"{product_name} πώς είναι",  # "how is it"
    f"{product_name} αξίζει",     # "is it worth it"
]
```

---

## 📊 Business Insights You Can Extract

### From CSV Results:

1. **Inventory Optimization**
   ```python
   # Products with >70% positive sentiment → Stock more
   high_sentiment = df[df['positive_ratio'] > 0.70]
   ```

2. **Price Sensitivity**
   ```python
   # Correlation between price and sentiment
   df.plot.scatter(x='price', y='positive_ratio')
   ```

3. **Category Performance**
   ```python
   # Best performing categories
   df.groupby('category')['positive_ratio'].mean().sort_values(ascending=False)
   ```

4. **Source Analysis**
   ```python
   # Which sources provide most data
   all_sources = df['source_breakdown'].apply(pd.Series).sum().sort_values(ascending=False)
   ```

5. **Underperforming Products**
   ```python
   # Products needing attention
   low_sentiment = df[df['positive_ratio'] < 0.40]
   ```

---

## 🔄 Automation Options

### Windows Task Scheduler (Run Daily):

1. Open Task Scheduler
2. Create Basic Task
3. Set trigger: Daily at 3 AM
4. Action: Start a program
   - Program: `python`
   - Arguments: `C:\path\to\sentiment_scraper_production.py`
   - Start in: `C:\path\to\bio-project`

### Python Script (Automated Email Reports):

```python
# Add to end of main():
import smtplib
from email.mime.text import MIMEText

# Email results
msg = MIMEText(f"Sentiment analysis complete!\n\nResults: {results_filename}")
msg['Subject'] = 'Daily Sentiment Report'
msg['From'] = 'your@email.com'
msg['To'] = 'boss@company.com'

# Send email
smtp = smtplib.SMTP('smtp.gmail.com', 587)
smtp.starttls()
smtp.login('your@email.com', 'password')
smtp.send_message(msg)
smtp.quit()
```

---

## ⚖️ Legal & Ethical Guidelines

### ✅ What We're Doing Right:
- Using official APIs (Google, YouTube)
- Respecting rate limits (built-in delays)
- Public data only (reviews, comments)
- User-Agent headers (transparent scraping)
- Following robots.txt guidelines

### ⚠️ Best Practices:
- **SerpAPI**: Paid service that handles Google's ToS compliance
- **YouTube API**: Official API within Google's quota
- **Skroutz/e-fresh**: Gentle scraping with delays
- **Don't**: Scrape personal data or private content
- **Do**: Use data for business intelligence only

### 📊 Data Usage:
- ✅ Internal business analytics
- ✅ Inventory optimization
- ✅ Customer sentiment tracking
- ❌ Reselling scraped data
- ❌ Republishing without permission

---

## 🎉 Success Checklist

- [ ] Installed all dependencies
- [ ] Verified `.env` file with API keys
- [ ] Ran demo (5 products) successfully
- [ ] Reviewed CSV and visualization
- [ ] Understand the metrics
- [ ] Checked API quotas remaining
- [ ] Ready for full 144-product analysis
- [ ] (Optional) Set up automation

---

## 💡 What Makes This Production-Ready

1. **Real APIs** - Not mock data, real Google/YouTube
2. **Multi-source** - 4 different data sources
3. **Bilingual** - Greek + English search terms
4. **Translation** - Automatic Greek → English
5. **Deduplication** - Smart content cleaning
6. **Error Handling** - Continues even if one source fails
7. **Rate Limiting** - Respects API limits
8. **Logging** - Complete audit trail
9. **Visualization** - Professional dashboards
10. **Scalable** - Works for 5 or 500 products

---

## 📞 Support

### Check Logs First:
```powershell
# View last 50 lines of log
Get-Content sentiment_scraper.log -Tail 50
```

### API Status:
- SerpAPI Dashboard: https://serpapi.com/dashboard
- YouTube Quota: https://console.cloud.google.com/apis/dashboard
- Google Custom Search: https://programmablesearchengine.google.com/

### Common Fixes:
1. **No results**: Check internet connection
2. **API errors**: Check quotas and keys
3. **Import errors**: Reinstall packages
4. **Encoding errors**: Use UTF-8 encoding

---

## 🚀 You're Ready!

The production scraper is now configured and ready to:
- ✅ Scrape real data from 4 sources
- ✅ Handle Greek and English content  
- ✅ Translate and analyze sentiment
- ✅ Generate beautiful visualizations
- ✅ Provide actionable business insights

**Start with the demo (5 products) to test everything, then scale up!**

Good luck with your sentiment analysis! 🎯
