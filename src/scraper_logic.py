import os
import json
import time
import requests
from bs4 import BeautifulSoup
from datetime import datetime
import re

class SteamFastScraper:
    def __init__(self, json_file):
        self.json_file = json_file 
        
        self.cookies = {
            'birthtime': '946684801',
            'lastagecheckage': '1-January-2000',
            'wants_mature_content': '1'
        }
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
    
    def scrape_all(self, game_url):
        """
        Modified for Fast Requests with Auto-Retry and Success Signaling.
        """
        max_retries = 3
        for attempt in range(max_retries):
            try:
                # Step 1: Fetch the page
                response = requests.get(game_url, cookies=self.cookies, headers=self.headers, timeout=15)
                
                # Check for Success
                if response.status_code == 200:
                    soup = BeautifulSoup(response.text, 'html.parser')
                    game_data = {"url": game_url}

                    # Step 2: Extract All Features
                    game_data.update(self._extract_game_name(soup))
                    game_data.update(self._extract_release_date(soup))
                    game_data.update(self._extract_price(soup))
                    game_data.update(self._extract_dev_pub(soup))
                    game_data.update(self._extract_tags(soup))
                    game_data.update(self._extract_genres(soup))
                    game_data.update(self._extract_languages(soup))
                    game_data.update(self._extract_reviews(soup))
                    game_data.update(self._extract_sys_reqs(soup))
                    
                    # Step 3: Save Progress
                    self.save_to_json(game_data)
                    return True

                # Check for Rate Limiting (Too many requests)
                elif response.status_code == 429:
                    print(f"🛑 Rate limited. Waiting 30s... (Attempt {attempt+1}/{max_retries})")
                    time.sleep(30)
                
                else:
                    print(f"⚠️ Status {response.status_code} on {game_url}")
                    # Don't return False yet, let the retry loop try again

            except Exception as e:
                print(f"🔄 Retry {attempt+1}/{max_retries} for {game_url} due to: {e}")
                if attempt < max_retries - 1:
                    time.sleep(5) # Wait before retrying
                else:
                    # Final failure after all retries
                    with open("failed_links.txt", "a", encoding='utf-8') as f:
                        f.write(f"{game_url} | Error: {str(e)}\n")
                    return False # SIGNAL FAILURE to the main loop

        return False # Fallback failure
          
    def _extract_game_name(self, soup):
        """Internal helper to get the game title"""
        data = {}
        # Target the unique ID seen in your screenshot
        name_div = soup.find('div', id='appHubAppName')
        if name_div:
            data['game_name'] = name_div.get_text(strip=True)
        else:
            data['game_name'] = "Unknown Title"
        return data
    
    def _extract_price(self, soup):
        """Internal helper to get the price and clean it as a float"""
        data = {}
        # Try to find the price div
        price_div = soup.find('div', class_='game_purchase_price')
        
        # Initialize the value
        final_price = 0.0
        
        if price_div:
            price_text = price_div.get_text(strip=True)
            
            # If it's not "Free", we clean the string into a float
            if "Free" not in price_text:
                try:
                    # Remove currency symbols and commas, then convert to float
                    clean_value = re.sub(r'[^\d.]', '', price_text.replace(',', ''))
                    final_price = float(clean_value)
                except:
                    final_price = 0.0
        
        # Following your rule: The cleaned float is the main feature
        data['price'] = final_price
            
        return data
    
    def _extract_reviews(self, soup):
        """Internal helper for reviews"""
        data = {}
        # Target the main review row seen in your screenshots
        a_tag = soup.find('a', class_='user_reviews_summary_row')
        
        if a_tag:
            summary_span = a_tag.find('span', class_='game_review_summary')
            count_span = a_tag.find('span', class_='responsive_hidden')
            percent_span = a_tag.find('span', class_='nonresponsive_hidden')
            
            data['review_summary'] = summary_span.get_text(strip=True) if summary_span else "No Rating"
            data['review_count'] = count_span.get_text(strip=True).replace('(', '').replace(')', '').strip() if count_span else "0"
            if percent_span:
                percent_text = percent_span.get_text(strip=True)
                match = re.search(r'\d+%', percent_text)
                data['review_percent'] = match.group() if match else "0%"
            else:
                data['review_percent'] = "0%"
                
        return data

    def _extract_release_date(self, soup):
        """Internal helper for dates"""
        data = {}
        date_div = soup.find('div', class_='date')
        if date_div:
            raw_date = date_div.get_text(strip=True) # "21 Aug, 2012"
            try:
                # Converts "21 Aug, 2012" to a standard format like "2012-08-21"
                clean_date = datetime.strptime(raw_date, "%d %b, %Y").strftime("%Y-%m-%d")
                data['release_date'] = clean_date
            except:
                # If the date is weird (e.g., "Coming Soon"), keep the original text
                data['release_date'] = raw_date
        return data
    
    def _extract_dev_pub(self, soup):
        """Internal helper to get Developer and Publisher names"""
        data = {}
        
        # 1. Extract Developer
        dev_list = soup.find('div', id='developers_list')
        if dev_list:
            # We get all <a> tags in case there is more than one developer
            devs = [a.get_text(strip=True) for a in dev_list.find_all('a')]
            data['developer'] = ", ".join(devs)
        else:
            data['developer'] = "N/A"

        # 2. Extract Publisher
        # We look for the 'dev_row' that contains the text 'Publisher:'
        pub_row = soup.find('div', string=lambda t: t and 'Publisher:' in t)
        if pub_row:
            # The name is in the next sibling div with class 'summary column'
            pub_div = pub_row.find_next_sibling('div', class_='summary column')
            if pub_div:
                pubs = [a.get_text(strip=True) for a in pub_div.find_all('a')]
                data['publisher'] = ", ".join(pubs)
        
        # Fallback: if the fancy search fails, look for the second dev_row
        if 'publisher' not in data:
            all_rows = soup.find_all('div', class_='dev_row')
            if len(all_rows) >= 2:
                pubs = [a.get_text(strip=True) for a in all_rows[1].find_all('a')]
                data['publisher'] = ", ".join(pubs)
            else:
                data['publisher'] = "N/A"

        return data
    
    def _extract_tags(self, soup):
        """Internal helper to get all popular tags"""
        data = {}
        # Target the specific container for popular tags
        tag_container = soup.find('div', class_='glance_tags popular_tags')
        
        if tag_container:
            # Get text from every <a> tag with class 'app_tag'
            tags_list = [a.get_text(strip=True) for a in tag_container.find_all('a', class_='app_tag')]
            data['tags'] = tags_list
        else:
            data['tags'] = []
            
        return data
    
    def _extract_languages(self, soup):
        """Internal helper to get available languages in a list"""
        data = {}
        languages_list = []
        
        # 1. Find the language table rows
        # We look for <td> tags with class 'ellipsis' which hold the names
        lang_elements = soup.find_all('td', class_='ellipsis')
        
        for el in lang_elements:
            lang_name = el.get_text(strip=True)
            if lang_name:
                # Some rows might have extra text like "Spanish - Spain"
                # We can keep it as is or clean it further
                languages_list.append(lang_name)
        
        # 2. Store in list format for JSON
        data['languages'] = list(set(languages_list))
        return data
    
    def _extract_genres(self, soup):
        """Internal helper to get game genres in a list"""
        data = {}
        # Find the span that contains the genre links
        genre_span = soup.find('span', {'data-panel': '{"flow-children":"row"}'})
        
        if genre_span:
            # Extract text from all <a> tags inside this specific span
            genres_list = [a.get_text(strip=True) for a in genre_span.find_all('a')]
            # Clean out any empty strings if they exist
            data['genres'] = [g for g in genres_list if g]
        else:
            data['genres'] = []
            
        return data
    
    def _extract_sys_reqs(self, soup):
        """Internal helper to return requirements as two separate features"""
        # Initialize the two separate feature dictionaries
        win_data = {}
        linux_data = {}
        
        # Find all system requirement containers
        containers = soup.find_all('div', class_='game_area_sys_req')

        for container in containers:
            os_type = container.get('data-os')
            
            # Extract list items
            items = container.find_all('li')
            req_dict = {}
            for item in items:
                full_text = item.get_text(strip=True)
                if ":" in full_text:
                    key, value = full_text.split(":", 1)
                    req_dict[key.strip()] = value.strip()
            
            # Assign to the correct separate feature based on the OS
            if os_type == "win":
                win_data = req_dict
            elif os_type == "linux":
                linux_data = req_dict

        # Return them as two separate keys for your main dictionary
        return {
            "windows_requirements": win_data,
            "linux_requirements": linux_data
        }
    
    def save_to_json(self, data):
        # Your existing robust saving logic
        file_data = []
        if os.path.exists(self.json_file):
            with open(self.json_file, 'r', encoding='utf-8') as f:
                try: file_data = json.load(f)
                except: file_data = []
        file_data.append(data)
        with open(self.json_file, 'w', encoding='utf-8') as f:
            json.dump(file_data, f, indent=4)
            
