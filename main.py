from src.scraper_logic import SteamFastScraper
from itertools import islice
import os
import time

def get_link_chunk(filename="failed_links.txt", start=0, chunk_size=985):
    scraper = SteamFastScraper("120000-150000.json")
    
    if not os.path.exists(filename):
        print(f"Error: {filename} not found!")
        return

    with open(filename, "r", encoding='utf-8') as f:
        chunks = list(islice(f, start, start + chunk_size))
        test_links = [link.strip() for link in chunks if link.strip()]
        
    total_found = len(test_links)
    print(f"Scrape Started: {start} to {start + chunk_size} ({total_found} links)")

    for i, link in enumerate(test_links):
        print(f"[{i+1}/{total_found}] Scraping: {link}")
        scraper.scrape_all(link)
        time.sleep(0.5) 

    print(f"\nChunk complete. Results in 120000-150000.json")


if __name__ == "__main__":
    
    get_link_chunk(start=0, chunk_size=985)
    
    # total_to_scrape = 10000 
    # batch_size = 500
    # current_start = int(input("Enter the current start point: "))

    # for _ in range(total_to_scrape // batch_size):
    #     print(f"\n--- Starting New Batch at {current_start} ---")
    #     get_link_chunk(start=current_start, chunk_size=batch_size)
    #     current_start += batch_size
        
    #     # Give your CPU/PCH a 30-second "cool down" break
    #     print("Taking a 30s breather...")
    #     time.sleep(30)