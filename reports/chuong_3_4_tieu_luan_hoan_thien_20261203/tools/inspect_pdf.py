"""Reuse the PDF page renderer without altering previous report artifacts."""
from pathlib import Path
import importlib.util
OUT=Path(__file__).resolve().parents[1];PREV=OUT.parent/'chuong_3_4_tieu_luan_20261203'
spec=importlib.util.spec_from_file_location('pdf_review',PREV/'tools/inspect_pdf.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
module.OUT=OUT;module.BASE='BAO_CAO_CHUONG_3_4_TIEU_LUAN_HOAN_THIEN'
if __name__=='__main__':module.main()
