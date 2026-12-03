from pathlib import Path
import importlib.util
OUT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('pdf_review',OUT.parent/'chuong_3_4_tieu_luan_20261203/tools/inspect_pdf.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
m.OUT=OUT;m.BASE='BAO_CAO_CHUONG_3_4_KHAC_PHUC'
if __name__=='__main__':m.main()
