"""Freeze source excerpts and read actual DOCX inputs; never execute indexing."""
from pathlib import Path
import ast,textwrap,json,hashlib,zipfile,xml.etree.ElementTree as ET
OUT=Path(__file__).resolve().parents[1];PREV=OUT.parent/'chuong_3_4_tieu_luan_20261203';ORIGINAL=OUT.parent/'chuong_3_4_20261203';ROOT=OUT.parents[1]
EVID=OUT/'evidence';EVID.mkdir(exist_ok=True,parents=True)
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main';M='http://schemas.openxmlformats.org/officeDocument/2006/math'

def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()

def main():
    prior=json.loads((PREV/'evidence/protection.json').read_text(encoding='utf-8-sig'))
    protected={p:sha(p) for p in prior['protected_files'] if Path(p).is_file() and not Path(p).name.startswith('~$')}
    for p in [*PREV.glob('*.*'),*PREV.glob('figures/*.png')]:
        if p.is_file() and not p.name.startswith('~$'):protected[str(p)]=sha(p)
    (EVID/'protected_before.json').write_text(json.dumps(protected,ensure_ascii=False,indent=2),encoding='utf-8')
    documents={}
    for key,p in [('chapters_1_2',Path(r'C:\Users\ZEADYONE\Downloads\btl-nhom-18 (1).docx')),('previous_thesis',PREV/'BAO_CAO_CHUONG_3_4_TIEU_LUAN.docx')]:
        with zipfile.ZipFile(p) as z:
            root=ET.fromstring(z.read('word/document.xml'))
            blocks=[''.join(x.itertext()) for x in root.findall('.//w:t',{'w':W})]
            math=[''.join(x.itertext()) for x in root.findall('.//m:oMath',{'m':M})]
            documents[key]=dict(sha256=sha(p),paragraphs=len(root.findall('.//w:p',{'w':W})),equations=len(math),text='\n'.join(blocks),equation_text=math)
    assert documents['chapters_1_2']['equations']==59 and documents['previous_thesis']['equations']==47
    (EVID/'input_documents.json').write_text(json.dumps(documents,ensure_ascii=False,indent=2),encoding='utf-8')
    snippets={}
    def S(key,file,scope,start=None,end=None):
        p=ROOT/file;src=p.read_text(encoding='utf-8');lines=src.splitlines();tree=ast.parse(src)
        nodes=tree.body
        if scope:
            current=None
            for name in scope.split('.'):
                current=next(n for n in nodes if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)) and n.name==name);nodes=current.body
            lo,hi=current.lineno-1,current.end_lineno
        else:lo,hi=0,len(lines)
        if start:
            options=[i for i in range(lo,hi) if start in lines[i]]
            assert len(options)==1,(key,start,options);lo=options[0]
        if end:
            options=[i for i in range(lo,hi) if end in lines[i]]
            assert options,(key,end,options);hi=options[0]+1
        code=textwrap.dedent('\n'.join(lines[lo:hi])).strip('\n')
        snippets[key]=dict(module=file.replace('/','.')[:-3],scope=scope,first_line=lo+1,last_line=hi,source_sha256=sha(p),code=code)
    pc='app/preprocessing/core.py';co='app/features/color.py';tx='app/features/texture.py';ga='app/features/gabor.py';sh='app/features/shape.py';hu='app/features/hu.py';ho='app/features/hog.py';no='app/features/normalization.py';si='app/retrieval/similarity.py';pi='app/pipeline.py';db='app/database.py';inc='app/datasets/incremental.py';se='app/retrieval/search.py'
    S('LOAD',pc,'load_image','    try:','image = _decode_oriented')
    S('DECODE',pc,'_decode_oriented','image = cv2.imdecode','        return None')
    S('EXIF',pc,'_decode_oriented','with Image.open(BytesIO(data))','native_orientation = metadata.format')
    S('PREPROCESS',pc,'preprocess_array','bgr, alpha =')
    S('SEGMENT',pc,'YoloBirdSegmenter.segment','result = self._load().predict(','            )[0]')
    S('SELECT_MASK',pc,'YoloBirdSegmenter.segment','binary = mask > 0.5','candidates.append')
    S('CLEAN',pc,'clean_mask','kernel = cv2.getStructuringElement','return closed.astype')
    S('COMPONENTS',pc,'validate_mask','component_count, _, component_stats','num_components =')
    S('CROP',pc,'normalize_bird','bbox = mask_bbox(cleaned)','height, width = crop_mask.shape')
    S('RESIZE',pc,'normalize_bird','scale = min(config.target_size','    ).astype(bool)')
    S('PAD',pc,'normalize_bird','canvas = np.zeros','canvas[~canvas_mask] = 0')
    S('COLOR_CALL',co,'extract_color_features','hsv = cv2.cvtColor','global_histogram =')
    S('HSV_HIST',co,'_joint_hsv_histogram','saturation_weights =','histogram = histogram.astype')
    S('HSV_SMOOTH',co,'_joint_hsv_histogram','    histogram = (','return histogram')
    S('HSV_SELECT',co,'_joint_hsv_histogram','pixels = hsv[','return np.zeros')
    S('SPATIAL',co,'extract_color_features','boundaries = np.linspace','    vector = np.concatenate')
    S('GLCM_QUANT',tx,'extract_texture_features','quantized = np.minimum','glcm = np.column_stack')
    S('GLCM_PAIR',tx,'_masked_glcm','source = quantized','    return matrix')
    S('GLCM_STATS',tx,'_glcm_properties','levels = matrix.shape','marginal_i = matrix.sum')
    S('GLCM_SPECIAL',tx,'_glcm_properties','denominator = std_i * std_j','return contrast, energy')
    S('GABOR_KERNEL',ga,'_kernel','kernel = cv2.getGaborKernel','    return kernel')
    S('GABOR_IMAGE',ga,'extract_gabor_features','gray = cv2.cvtColor','    )')
    S('GABOR_FILTER',ga,'extract_gabor_features','erosion_radius =','statistics.extend')
    S('SIL_PREP',sh,'_bbox_normalized_mask','x1, y1, x2, y2 = bbox','return cv2.resize')
    S('SIL_GRID',sh,'_silhouette_grid')
    S('HU',hu,'extract_hu_moments','raw = cv2.HuMoments','result = np.nan_to_num')
    S('HOG',ho,'extract_hog_features','gray = cv2.cvtColor','    ).astype(np.float32)')
    S('FIT_GLCM',no,'FeatureNormalizers.fit','glcm = StandardScaler().fit(','        )')
    S('SCALE',no,'FeatureNormalizers.transform','texture = bundle.texture.copy()','        )[0]')
    S('SCALE_HU',no,'FeatureNormalizers.transform','= self.hu.transform(','        )[0]')
    S('PIPELINE',pi,'BirdCBIRPipeline.fit_dataset','self.normalizers = FeatureNormalizers.fit','self.distance_scaling = fit_distance_scaling')
    S('SAVE_SCALERS',no,'FeatureNormalizers.save','joblib.dump(self.glcm','joblib.dump(self.hu')
    S('LOAD_ARTIFACTS',pi,'BirdCBIRPipeline.from_saved_artifacts','        return cls(')
    S('CONNECT',db,None,'engine = create_engine','SessionLocal = sessionmaker')
    S('TABLES',db,'create_tables','from app.models import','Base.metadata.create_all')
    S('INSERT',inc,'commit_prepared','            record = ImageRecord(','            session.add(record)')
    S('FLUSH',inc,'commit_prepared','        session.flush()','        actual = read_records(session)')
    S('COMMIT',inc,'commit_prepared','        session.commit()','        session.commit()')
    S('ROLLBACK',inc,'commit_prepared','        session.rollback()','        raise')
    S('READ',se,'search_similar_images','records = session.scalars(','    ).all()')
    S('VALIDATE','app/features/extractor.py','FeatureBundle.validate','expected =','        return self')
    S('VECTOR_READ',se,'search_similar_images','            FeatureBundle(','            ).validate()')
    S('VERSION',inc,'prepare','    if any(r.feature is None','        raise ValueError')
    S('CHI',si,'chi_square_distance')
    S('EUCLIDEAN',si,'euclidean_distance')
    S('P95',si,'DistanceRange.normalize','return float(np.clip')
    S('GROUP_COLOR',si,'component_distances','    color = config.color_joint_weight','    color = config.color_joint_weight')
    S('WEIGHTS',si,'effective_weights','weights = np.asarray','    return {')
    S('SCORE',si,'similarities','normalized = scaling.normalize')
    S('TOP5',pi,'BirdCBIRPipeline.rank','ranked.sort(','return ranked[:')
    S('DISTANCE_CALL',pi,'BirdCBIRPipeline.rank','            score = similarities(','            )')
    # Retain only whole statements: expand selections ending on the first line of a multi-line call.
    for key in ['PREPROCESS','GABOR_IMAGE']:
        assert snippets[key]['code']
    (EVID/'source_excerpts.json').write_text(json.dumps(snippets,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(dict(protected_files=len(protected),docx_inputs={k:dict(equations=v['equations'],paragraphs=v['paragraphs']) for k,v in documents.items()},source_excerpts=len(snippets)),ensure_ascii=False))

if __name__=='__main__':main()
