# 🔄 Checkpoint System Guide

## ✅ **SYSTEM READY!**

Your sentiment scraper now has a complete checkpoint and recovery system with multi-API key rotation.

---

## 🎯 What's Been Implemented

### 1. **Multi-API Key Rotation** ✅
- **GoogleSearchScraper**: Rotates between `SERP_API_1` and `SERP_API_2`
- **YouTubeScraper**: Rotates between `YOUTUBE_API_1` and `YOUTUBE_API_2`
- Automatic failover when API quotas are exhausted (429/403 errors)
- Logs which key is being used for debugging

### 2. **Checkpoint System** ✅
- **Auto-saves every 5 products** to `sentiment_checkpoint.json`
- **Auto-resume** on next run - skips already processed products
- **Crash protection** - saves checkpoint on any error
- **Keyboard interrupt handling** - Ctrl+C saves progress safely

### 3. **Progress Tracking** ✅
- Shows `[current/total]` progress counter
- Displays checkpoint status on startup
- Final cleanup removes checkpoint file when complete

---

## 🚀 How to Use

### **First Run (Resume from Product 58)**
```powershell
python sentiment_scraper_production.py
```

**What happens:**
1. ✅ Loads checkpoint with 57 products already processed
2. 📂 Displays: "Resuming from checkpoint: 57 products already processed"
3. 🔄 Starts from product #58
4. 💾 Saves progress every 5 products
5. 🎯 Processes all 144 products

### **If Interrupted (Ctrl+C or Error)**
```powershell
# Just run again - it auto-resumes!
python sentiment_scraper_production.py
```

**What happens:**
1. 📂 Loads checkpoint automatically
2. ⏩ Skips already processed products
3. ▶️ Continues from where it stopped

---

## 📊 Your Current Status

```
✅ Products processed: 57/144 (39.6%)
📍 Stopped at: Row 58 - "Papadopoulos Cocoa Filled Biscuits"
🔑 API Keys available:
   - SERP_API_1, SERP_API_2 (Google Search)
   - YOUTUBE_API_1, YOUTUBE_API_2 (YouTube Comments)
   - SEARCH_API (not yet integrated)
```

---

## 🔑 API Key Rotation Logic

### Google Search (SerpAPI)
```python
Search 1 → SERP_API_1
Search 2 → SERP_API_2
Search 3 → SERP_API_1  # Cycles back
...
If 429 error → try next key
If all keys exhausted → skip source
```

### YouTube API
```python
Request 1 → YOUTUBE_API_1
Request 2 → YOUTUBE_API_2
Request 3 → YOUTUBE_API_1  # Cycles back
...
If 403 quota error → try next key
If all keys exhausted → skip source
```

---

## 💾 Checkpoint File Format

**Location**: `sentiment_checkpoint.json`

**Contents**: Array of processed product results
```json
[
  {
    "product_name": "Kefalotiri Thessaly Messina Cheese",
    "brand": "Messina",
    "sentiment": "positive",
    "confidence": 0.85,
    "total_mentions": 15,
    ...
  },
  ...
]
```

**Auto-cleanup**: File deleted when all 144 products complete

---

## 🎛️ Rate Limiting

- **3-5 seconds** random delay between products
- Prevents API rate limit issues
- Respects website scraping etiquette

---

## 📈 Output Files

### During Processing
- `sentiment_checkpoint.json` - Progress checkpoint (deleted when done)

### After Completion
- `sentiment_analysis_REAL_YYYYMMDD_HHMMSS.csv` - Full results
- `sentiment_dashboard_YYYYMMDD_HHMMSS.png` - 8-chart visualization

---

## 🛡️ Safety Features

1. **Crash Recovery**: Saves checkpoint on any error
2. **User Interrupt**: Ctrl+C saves progress safely
3. **Duplicate Prevention**: Skips already processed products
4. **API Failover**: Tries all keys before giving up
5. **Error Logging**: Full traceback for debugging

---

## 📝 What Happens Next

### When You Run It:
```
🚀 Masoutis Product Sentiment Analysis - PRODUCTION VERSION
   Multi-API rotation + Checkpoint system
======================================================================

🔑 API Keys Loaded:
   - SerpAPI: 2 keys
   - YouTube: 2 keys

✅ Loaded 144 products from dataset

📂 Resuming from checkpoint: 57 products already processed
   Starting from product #58

📦 Initializing scrapers and analyzers...

🔄 Processing 144 products total

[58/144] Processing: Papadopoulos Cocoa Filled Biscuits...
   🔍 Searching Google (key index: 0)...
   🎥 Searching YouTube (key index: 0)...
   🛒 Scraping Skroutz.gr...
   🏪 Scraping e-fresh.gr...
   📊 Analyzing sentiment...

[59/144] Processing: Next product...
...
```

---

## ⚠️ If All APIs Exhausted

The script will:
1. ✅ Save final checkpoint
2. ✅ Save partial results to CSV
3. ✅ Show summary of what was collected
4. ❌ Note which sources failed

**You can then:**
- Get more API keys
- Update `.env` file
- Run script again to continue

---

## 🎯 Expected Results

### Full Run (144 products)
- **Time**: ~15-20 minutes (with 3-5 sec delays)
- **API Calls**: ~1,500-2,000 total
  - Google: ~5 searches per product × 144 = 720 searches
  - YouTube: ~5-10 API calls per product × 144 = 720-1,440 calls
  - Skroutz/e-fresh: No API limits (web scraping)

### Data Quality
- **10-50 mentions per product** (varies by popularity)
- **Multi-source**: Google, YouTube, Greek e-commerce
- **Bilingual**: Greek + English content
- **Sentiment**: TextBlob + VADER ensemble analysis

---

## 🐛 Troubleshooting

### "No checkpoint found"
✅ Normal - first run or completed analysis

### "Resuming from checkpoint: X products"
✅ Expected - continuing previous run

### "All API quotas exhausted"
⚠️ Need more API keys or wait 24 hours for quota reset

### Emoji display errors in PowerShell
✅ Harmless - data still saves correctly

---

## 🎉 Ready to Go!

**Just run:**
```powershell
python sentiment_scraper_production.py
```

The system will automatically:
- ✅ Load your checkpoint (57 products done)
- ✅ Resume from product #58
- ✅ Rotate API keys intelligently
- ✅ Save progress every 5 products
- ✅ Complete all 144 products
- ✅ Generate final CSV + visualization

**No manual intervention needed!**

---

**Last Updated**: System fully implemented with multi-API rotation and checkpoint recovery
**Status**: ✅ **READY FOR PRODUCTION RUN**
