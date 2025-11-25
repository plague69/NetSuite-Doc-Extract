import os
import re
from bs4 import BeautifulSoup

# --- CONFIGURATION ---
SOURCE_FILE = 'nsdoc.html'  # Replace with your actual file path
OUTPUT_DIR = 'extracted_html_files'
# ---------------------

def sanitize_filename(text):
    """
    Removes illegal characters for filenames (Windows/Linux safe).
    Replaces spaces with underscores and strips outer whitespace.
    """
    # Remove invalid characters: < > : " / \ | ? *
    text = re.sub(r'[<>:"/\\|?*]', '', text)
    # Optional: Replace spaces with underscores for cleaner filenames
    text = text.strip().replace(' ', '_')
    return text[:255] # Truncate to max filename length

def extract_divs():
    # 1. Create output directory if it doesn't exist
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
        print(f"Created directory: {OUTPUT_DIR}")

    # 2. Load the large HTML file
    print(f"Reading {SOURCE_FILE}...")
    try:
        with open(SOURCE_FILE, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"Error: Could not find file '{SOURCE_FILE}'")
        return

    # 3. Parse HTML
    # using 'lxml' is faster for large files, fallback to 'html.parser' if not installed
    try:
        soup = BeautifulSoup(content, 'lxml')
    except ImportError:
        print("Note: lxml not found, using html.parser (slower but works)")
        soup = BeautifulSoup(content, 'html.parser')

    # 4. Find target elements
    targets = soup.find_all('div', class_='ns-support-ga')
    print(f"Found {len(targets)} elements. Starting extraction...")

    count = 0
    for element in targets:
        # Find the h1 inside the div
        h1_tag = element.find('h1')
        
        if h1_tag:
            # Get text and clean it for use as a filename
            raw_name = h1_tag.get_text()
            filename = sanitize_filename(raw_name)
        else:
            # Fallback if no h1 is present
            filename = f"untitled_element_{count}"

        # Ensure filename is not empty
        if not filename:
            filename = f"empty_h1_{count}"

        # Write to file
        output_path = os.path.join(OUTPUT_DIR, f"{filename}.html")
        
        # Write the HTML of the element
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(str(element)) # Use element.prettify() if you want formatted HTML

        count += 1

    print(f"Success! Extracted {count} files to '/{OUTPUT_DIR}'")

if __name__ == "__main__":
    extract_divs()