# 🎮 SteamDB Game Scraper

A fast, robust Python scraper that collects detailed game data from the **Steam Store** — including pricing, reviews, tags, genres, system requirements, and more.

The full scraped dataset is available on **Kaggle** (link below).

---

## 📦 Dataset

> 🔗 **[Steam Games Dataset on Kaggle](#)** ← replace with your link

The dataset contains **180,000+ Steam games** with the following features per game:

| Feature | Description |
|---|---|
| `url` | Steam store page URL |
| `game_name` | Title of the game |
| `release_date` | Release date (YYYY-MM-DD) |
| `price` | Price in INR (0.0 = Free) |
| `developer` | Developer name(s) |
| `publisher` | Publisher name(s) |
| `tags` | List of popular user tags |
| `genres` | List of genres |
| `languages` | List of supported languages |
| `review_summary` | Overall review label (e.g. "Very Positive") |
| `review_count` | Total number of reviews |
| `review_percent` | Positive review percentage |
| `windows_requirements` | Windows system requirements |
| `linux_requirements` | Linux system requirements |

---

## 📁 Project Structure

```
STEAM_DB/
├── src/
│   ├── __init__.py
│   └── scraper_logic.py      # core scraper class
├── database/                 # scraped data chunks (not pushed to GitHub)
├── main.py                   # entry point — run scraping from here
├── game_links.txt            # list of all Steam game URLs
├── requirements.txt          # Python dependencies
└── README.md
```

---

## ⚙️ How It Works

**Step 1 — Links**
All Steam game URLs are stored in `game_links.txt` — one URL per line.

**Step 2 — Scraping in chunks**
`main.py` reads the links file in configurable chunks and passes each URL to `SteamFastScraper`.

**Step 3 — Data extraction**
For each game page, the scraper extracts:
- Game name, price, release date
- Developer and publisher
- Tags, genres, languages
- Reviews and system requirements

**Step 4 — Auto retry & failure handling**
- Each URL is retried up to **3 times** on failure
- Rate limit (429) triggers a **30 second wait**
- Failed URLs are logged to `failed_links.txt` for reprocessing

**Step 5 — Saved in chunks**
Data is saved in chunked JSON files (e.g. `55000-60000.json`) to avoid memory issues.

---

## 🚀 How to Run

**1. Clone the repo**
```bash
git clone https://github.com/SumanGouda/steamdb-scraper.git
cd steam-scraper
```

**2. Install dependencies**
```bash
pip install -r requirements.txt
```

**3. Run the scraper**
```bash
python main.py
```

**4. To scrape in batches** — uncomment the batch loop in `main.py` and set your start point:
```python
current_start = int(input("Enter the current start point: "))
```

---

## 🛠️ Tech Stack

- **Python 3**
- **Requests** — HTTP requests
- **BeautifulSoup4** — HTML parsing
- **itertools** — memory efficient chunking

---

## 💡 Ideas for Analysis

- Which genres dominate the Steam platform?
- How does pricing vary across developers?
- Can you predict a game's review score from its tags?
- Which languages are most supported?
- How have game releases trended over the years?

---

## ⚠️ Disclaimer

This scraper is for **educational and research purposes only.**
Please respect Steam's terms of service and use responsibly.

---

## 🙋‍♂️ Author

Made with ❤️ and a lot of scraping patience.
If you use this dataset — drop a comment on Kaggle, I'd love to see what you build!