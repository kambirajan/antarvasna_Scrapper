import asyncio
import re
from urllib.parse import urlparse

from playwright.async_api import async_playwright


async def scrape_wordpress_post(url):
    parsed_url = urlparse(url)

    if parsed_url.scheme not in ("http", "https"):
        raise ValueError("Only HTTP and HTTPS URLs are allowed.")

    async with async_playwright() as p:
        # Set headless=True for production/faster scraping. 
        browser = await p.chromium.launch(headless=True)

        try:
            context = await browser.new_context(
                viewport={"width": 1920, "height": 1080},
                user_agent=(
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/131.0.0.0 Safari/537.36"
                ),
                locale="en-US"
            )

            page = await context.new_page()

            response = await page.goto(
                url,
                wait_until="domcontentloaded",
                timeout=60000
            )

            if response and response.status >= 400:
                raise Exception(f"Website returned HTTP {response.status}")

            await page.wait_for_timeout(2000)

            # Extract slug
            path = urlparse(page.url).path.rstrip("/")
            slug = path.split("/")[-1] if path else ""

            # Extract title
            title = ""
            title_selectors = [
                "h1.entry-title",
                "h1.wp-block-post-title",
                "article h1",
                "h1"
            ]

            for selector in title_selectors:
                locator = page.locator(selector).first
                if await locator.count() > 0:
                    text = await locator.text_content()
                    if text and text.strip():
                        title = text.strip()
                        break

            # Extract categories
            category_selectors = [
                ".cat-links a",
                ".entry-categories a",
                ".wp-block-post-terms a",
                "a[rel='category tag']"
            ]

            categories = []
            for selector in category_selectors:
                count = await page.locator(selector).count()
                for i in range(count):
                    element = page.locator(selector).nth(i)
                    text = await element.text_content()
                    if text:
                        text = text.strip()
                        if text and text not in categories:
                            categories.append(text)
                if categories:
                    break

            # Extract and CLEAN content
            content = ""
            content_selectors = [
                "article .entry-content",
                "article .post-content",
                ".wp-block-post-content",
                ".elementor-widget-theme-post-content",
                "article"
            ]

            for selector in content_selectors:
                locator = page.locator(selector).first
                if await locator.count() > 0:
                    try:
                        # Evaluate JavaScript in the browser to clean the DOM before extracting text
                        cleaned_content = await page.evaluate(
                            """
                            (selector) => {
                                const container = document.querySelector(selector);
                                if (!container) return '';

                                // Clone the container to avoid modifying the actual visible page DOM
                                const clone = container.cloneNode(true);

                                // 1. Remove meta div: <div class="meta single top">
                                clone.querySelectorAll('.meta.single.top').forEach(el => el.remove());

                                // 2. Remove audio player related elements
                                clone.querySelectorAll('.mejs-offscreen, .mejs-container, .wp-audio-shortcode, .mejs-audio').forEach(el => el.remove());
                                
                                // Remove specific story content section if it's related to the audio embed
                                clone.querySelectorAll('section.story-content.eos').forEach(el => el.remove());

                                // 3. Remove footer tags inside the content container/article
                                clone.querySelectorAll('footer').forEach(el => el.remove());

                                // 4. Remove comments section
                                clone.querySelectorAll('#comments, section#comments').forEach(el => el.remove());

                                // 5. CRITICAL: Remove ALL script, style, noscript, and iframe tags 
                                // to prevent ad code, analytics, or CSS from leaking into the text
                                clone.querySelectorAll('script, style, noscript, iframe').forEach(el => el.remove());

                                // Return the cleaned inner text
                                return clone.innerText.trim();
                            }
                            """,
                            selector
                        )

                        if cleaned_content and cleaned_content.strip():
                            # --- PYTHON FALLBACK CLEANUP ---
                            # 1. Remove any stray <script> tags that might have been parsed as plain text
                            cleaned_content = re.sub(
                                r'<script\b[^<]*(?:(?!<\/script>)<[^<]*)*<\/script>', 
                                '', 
                                cleaned_content, 
                                flags=re.IGNORECASE
                            )
                            
                            # 2. Specifically target and remove the raw text pattern of the ad code 
                            # if it leaked as plain text without <script> tags
                            cleaned_content = re.sub(
                                r'\(function\s*\(\)\s*\{[\s\S]*?document\.currentScript[\s\S]*?\}\)\(\);?', 
                                '', 
                                cleaned_content
                            )
                            
                            # 3. Clean up excessive blank lines left behind by removed DOM elements
                            cleaned_content = re.sub(r'\n\s*\n\s*\n+', '\n\n', cleaned_content)
                            
                            content = cleaned_content.strip()
                            break

                    except Exception as e:
                        print(f"Error extracting content for selector '{selector}': {e}")
                        continue

            return {
                "url": page.url,
                "slug": slug,
                "category": categories,
                "title": title,
                "content": content
            }

        finally:
            await browser.close()


def run_scraper(url):
    return asyncio.run(scrape_wordpress_post(url))