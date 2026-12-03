"""Capture actual CLEAN web pages without changing HTML, CSS, scores or source."""
from pathlib import Path
import sys,json,time,hashlib,urllib.request,uuid,mimetypes
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(OUT/'tools/browser_vendor'))
from playwright.sync_api import sync_playwright
BASE='http://127.0.0.1:8011';EV=OUT/'evidence/web';EV.mkdir(parents=True,exist_ok=True)
FIG=OUT/'figures';FIG.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    health=json.load(urllib.request.urlopen(BASE+'/api/health'));assert health['feature_version']=='v11-224-exif-7f'
    cases=json.loads((OUT.parent/'chuong_3_4_tieu_luan_20261203/evidence/additional_queries.json').read_text(encoding='utf-8'))[:5]
    evidence=[]
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',headless=True)
        context=browser.new_context(viewport=dict(width=1180,height=900),device_scale_factor=1.5)
        page=context.new_page();page.set_default_timeout(180000)
        for case in cases:
            name=case['case_id'];source=Path(case['source']);folder=EV/name;folder.mkdir(exist_ok=True)
            page.goto(BASE+'/');page.locator('#image-input').set_input_files(str(source));page.locator('#preview').wait_for(state='visible')
            if name=='Q1':page.screenshot(path=str(FIG/'web_upload_Q1.png'),full_page=True)
            tick=time.perf_counter()
            with page.expect_navigation(wait_until='load') as navigation:page.get_by_role('button',name='Tìm ảnh chim tương tự').click()
            response=navigation.value;assert response.status==200
            assert page.locator('.result-card').count()==5
            for image in page.locator('.result-card > img').all():image.scroll_into_view_if_needed()
            page.evaluate('Promise.all(Array.from(document.images).map(x=>x.decode().catch(()=>null)))')
            page.evaluate('window.scrollTo(0,0)')
            page.screenshot(path=str(FIG/f'web_results_{name}.png'),full_page=True)
            page.locator('.query-strip').screenshot(path=str(FIG/f'web_preprocessing_{name}.png'))
            cards=[]
            for rank,card in enumerate(page.locator('.result-card').all(),1):
                cards.append(dict(rank=rank,image_id=int(card.locator('img').get_attribute('src').split('/')[-1]),
                    label=card.locator('.species').inner_text(),score_text=card.locator('.overall strong').inner_text(),
                    group_scores=card.locator('.score b').all_inner_texts()))
            (folder/'actual_page.html').write_text(page.content(),encoding='utf-8')
            asset_urls=page.locator('.query-strip img').evaluate_all('(xs)=>xs.map(x=>x.getAttribute("src"))')
            for kind,url in zip(('original','processed','mask'),asset_urls):
                asset=context.request.get(BASE+url);assert asset.ok;(folder/(kind+'.png')).write_bytes(asset.body())
            # Exact numerical response from the same public pipeline, independently checked against visible rounded scores.
            api=context.request.post(BASE+'/api/search',multipart=dict(image=dict(name=source.name,mimeType=mimetypes.guess_type(source.name)[0] or 'image/png',buffer=source.read_bytes()),top_k='5',flip_horizontal='false'),timeout=180000)
            assert api.ok;payload=api.json();(folder/'api.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
            assert [c['image_id'] for c in cards]==[r['image_id'] for r in payload['results']]
            for card,result in zip(cards,payload['results']):assert card['score_text']==f"{result['similarity']*100:.1f}%"
            entry=dict(case=name,url=BASE+'/search',input_source=str(source),input_sha256=sha(source),
                screenshot=str(FIG/f'web_results_{name}.png'),screenshot_sha256=sha(FIG/f'web_results_{name}.png'),
                cards=cards,asset_urls=asset_urls,mask_quality=payload['mask_quality'],flip_horizontal=False,
                ui_and_api_same_top5=True,observed_workflow_ms=(time.perf_counter()-tick)*1000)
            evidence.append(entry);print(name,[c['image_id'] for c in cards],flush=True)
            (EV/'capture_manifest.json').write_text(json.dumps(dict(base_url=BASE,health=health,cases=evidence),ensure_ascii=False,indent=2),encoding='utf-8')
        page.goto(BASE+'/docs');page.locator('#operations-api-search_api_api_search_post').click(timeout=10000)
        page.screenshot(path=str(FIG/'web_swagger.png'),full_page=True)
        browser.close()
    # Direct end-to-end HTTP measurement of the real HTML search route; no stage subtraction.
    source=Path(cases[0]['source']);boundary='----CBIR'+uuid.uuid4().hex
    body=(f'--{boundary}\r\nContent-Disposition: form-data; name="top_k"\r\n\r\n5\r\n'
          f'--{boundary}\r\nContent-Disposition: form-data; name="flip_horizontal"\r\n\r\nfalse\r\n'
          f'--{boundary}\r\nContent-Disposition: form-data; name="image"; filename="Q1.png"\r\nContent-Type: image/png\r\n\r\n').encode()+source.read_bytes()+f'\r\n--{boundary}--\r\n'.encode()
    times=[]
    for i in range(10):
        req=urllib.request.Request(BASE+'/search',data=body,headers={'Content-Type':'multipart/form-data; boundary='+boundary})
        tick=time.perf_counter()
        with urllib.request.urlopen(req,timeout=180) as r:html=r.read();assert r.status==200 and html.count(b'class="result-card"')==5
        times.append((time.perf_counter()-tick)*1000);print('HTTP',i+1,times[-1],flush=True)
    result=dict(route='/search',method='POST',warm_server=True,iterations=10,input='Q1',top_k=5,flip_horizontal=False,
        times_ms=times,mean_ms=sum(times)/len(times),min_ms=min(times),max_ms=max(times),
        scope='Client before HTTP POST to complete HTML response body, including upload, decoding, YOLO, features, artifact reads, DB read, ranking and saving query PNGs; excludes subsequent image/CSS GET and browser paint.')
    (EV/'http_timings.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
if __name__=='__main__':main()
