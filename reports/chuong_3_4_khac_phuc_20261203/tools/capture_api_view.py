from pathlib import Path
import sys
OUT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(OUT/'tools/browser_vendor'))
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',headless=True)
    page=b.new_page(viewport=dict(width=1180,height=900),device_scale_factor=1.5)
    page.goto('http://127.0.0.1:8011/docs');op=page.locator('#operations-api-search_api_api_search_post');op.click()
    op.evaluate('(e)=>window.scrollTo(0,e.getBoundingClientRect().top+window.scrollY-15)')
    page.screenshot(path=str(OUT/'figures/web_swagger_detail.png'));b.close()
