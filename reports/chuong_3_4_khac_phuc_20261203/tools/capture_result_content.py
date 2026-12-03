"""Screenshot a contiguous query/results region of real pages, without pixel editing."""
from pathlib import Path
import sys,json,hashlib
OUT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(OUT/'tools/browser_vendor'))
from playwright.sync_api import sync_playwright
manifest=json.loads((OUT/'evidence/web/capture_manifest.json').read_text(encoding='utf-8'));rows=[]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',headless=True)
    page=b.new_page(viewport=dict(width=1180,height=900),device_scale_factor=1.5);page.set_default_timeout(180000)
    for case in manifest['cases']:
        page.goto(manifest['base_url']+'/');page.locator('#image-input').set_input_files(case['input_source'])
        with page.expect_navigation(wait_until='load'):page.get_by_role('button',name='Tìm ảnh chim tương tự').click()
        for img in page.locator('.result-card > img').all():img.scroll_into_view_if_needed()
        page.evaluate('Promise.all(Array.from(document.images).map(x=>x.decode().catch(()=>null)))');page.evaluate('window.scrollTo(0,0)')
        ids=page.locator('.result-card > img').evaluate_all('(xs)=>xs.map(x=>Number(x.getAttribute("src").split("/").pop()))')
        assert ids==[x['image_id'] for x in case['cards']]
        q=page.locator('.query-strip').bounding_box();grid=page.locator('.result-grid').bounding_box()
        clip=dict(x=q['x'],y=q['y'],width=q['width'],height=grid['y']+grid['height']-q['y'])
        dest=OUT/'figures'/f"web_results_content_{case['case']}.png"
        page.screenshot(path=str(dest),clip=clip,full_page=True)
        rows.append(dict(case=case['case'],url=page.url,image_ids=ids,file=str(dest),sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),clip_css_px=clip,method='Direct browser screenshot of contiguous query/results area; no HTML/CSS or pixel edits'))
        print(case['case'],'captured',flush=True)
    b.close()
(OUT/'evidence/web/content_screenshots.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
