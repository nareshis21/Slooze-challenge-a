import asyncio
import sys
import re

# Playwright setup for Windows Proactor loop
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

try:
    from playwright.sync_api import sync_playwright
    import trafilatura
except ImportError:
    pass

def crawl_url(url: str):
    """
    Fetches the URL and extracts textual content using Playwright for JS rendering.
    Includes fallback for pages without clear semantic tags.
    """
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=True,
                args=["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu"]
            )
            page = browser.new_page(
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            )
            
            # Wait for basic DOM content, avoiding networkidle for reliability
            page.goto(url, wait_until='domcontentloaded', timeout=30000)
            
            # Brief delay for client-side frameworks to paint
            page.wait_for_timeout(2000)
            
            html = page.content()
            browser.close()

        # Semantic extraction with trafilatura
        text = trafilatura.extract(html, favor_recall=True)
        
        # Fallback regex-based scraper for non-semantic pages
        if not text or len(text) < 100:
            html_clean = re.sub(r'<(script|style|noscript)[^>]*>.*?</\1>', ' ', html, flags=re.IGNORECASE | re.DOTALL)
            text_fallback = re.sub(r'<[^>]+>', ' ', html_clean)
            text_fallback = re.sub(r'\s+', ' ', text_fallback).strip()
            if text_fallback:
                text = text_fallback

        return text if text else None
    except Exception as e:
        print(f"Error crawling {url}: {e}")
        return None

if __name__ == "__main__":
    test_url = "https://example.com"
    print(f"Testing crawler for: {test_url}")
    content = crawl_url(test_url)
    if content:
        print(f"Extracted {len(content)} characters.")
    else:
        print("Crawl failed.")
