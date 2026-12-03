"""Static scientific figures from captured arrays only; no source image edits."""
from pathlib import Path
import json
import os
OUT=Path(__file__).resolve().parents[1]
os.environ['MPLCONFIGDIR']=str(OUT/'tools/mplcache')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np
import cv2

plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'figure.dpi':160})
FIG=OUT/'figures';FIG.mkdir(exist_ok=True)


def save(fig,name):
    fig.savefig(FIG/name,bbox_inches='tight',facecolor='white',dpi=180)
    plt.close(fig)


def diagram(name,nodes,edges,title,size=(12,6)):
    fig,ax=plt.subplots(figsize=size);ax.set(xlim=(0,12),ylim=(0,8));ax.axis('off');ax.set_title(title,fontsize=14,pad=16)
    for key,(x,y,w,h,label) in nodes.items():
        ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.06',edgecolor='black',facecolor='#f4f4f4'))
        ax.text(x+w/2,y+h/2,label,ha='center',va='center',fontsize=9,wrap=True)
    for a,b,label in edges:
        x,y,w,h,_=nodes[a];xx,yy,ww,hh,_=nodes[b]
        if name=='gallery_flow.png' and a=='fit' and b=='db':
            midx=x+w/2;endx=xx+ww/2
            ax.plot([midx,midx,endx],[y,.25,.25],color='black',lw=1.1)
            ax.annotate('',xy=(endx,yy),xytext=(endx,.25),arrowprops=dict(arrowstyle='->',color='black',lw=1.1))
            continue
        dx,dy=xx+ww/2-(x+w/2),yy+hh/2-(y+h/2)
        if abs(dx)>abs(dy):p=(x+w if dx>0 else x,y+h/2);q=(xx if dx>0 else xx+ww,yy+hh/2)
        else:p=(x+w/2,y+h if dy>0 else y);q=(xx+ww/2,yy if dy>0 else yy+hh)
        ax.annotate('',xy=q,xytext=p,arrowprops=dict(arrowstyle='->',color='black',lw=1.1))
        if label:ax.text((p[0]+q[0])/2,(p[1]+q[1])/2+.12,label,ha='center',fontsize=8,bbox=dict(facecolor='white',edgecolor='none',pad=1))
    save(fig,name)


def main():
    t=json.loads((OUT/'QUERY_TRACE.json').read_text(encoding='utf-8'));a=np.load(OUT/'evidence/query_arrays.npz')
    diagram('architecture.png',{
        'ui':(.2,6.5,2.4,1,'Trình duyệt / CLI\nẢnh + Top-K + flip'),
        'api':(3.5,6.5,3,1,'FastAPI / app.cli\nKiểm tra upload, gọi dịch vụ'),
        'pre':(8,6.5,3.4,1,'preprocessing.core\nEXIF → YOLO → mask → 224²'),
        'feat':(8,3.7,3.4,1.2,'features + pipeline\n7 descriptor → scaler có sẵn'),
        'db':(.3,3.7,3,1.2,'PostgreSQL\nimages + image_features\nMetadata, REAL[]'),
        'rank':(4.1,3.7,3,1.2,'retrieval.similarity\nQuét toàn gallery\nDistance → p95 → fusion'),
        'fs':(.3,.6,3,1.2,'File system\nPNG đã xử lý + scaler/p95\nYOLO weights'),
        'result':(4.1,.6,3,1.2,'pipeline.rank / templates\nTop-5 + 3 điểm nhóm\n→ JSON/HTML về trình duyệt'),
    },[('ui','api',''),('api','pre',''),('pre','feat',''),('feat','rank','query vector'),('db','rank','gallery vector'),('fs','db','đường dẫn'),('rank','result','')],'Kiến trúc thực thi CBIR — không lọc theo loài')
    diagram('gallery_flow.png',{
        'src':(.2,6.6,3,1,'DATA_SET: 1407 file\nload_image: BGR/BGRA'),
        'pre':(4.3,6.6,3.2,1,'EXIF + YOLO11l-seg\nMask + crop + pad 224²'),
        'png':(8.5,6.6,3,1,'PNG RGBA 224²\nFile system'),
        'raw':(4.3,3.8,3.2,1.2,'Extractor include_lbp=True\n3565D raw\n7 active + 28D LBP lưu'),
        'fit':(.2,1,3.2,1.3,'Lần tạo gallery rỗng\nfit scaler GLCM/Gabor/Hu\n→ transform → fit p95'),
        'append':(4.3,1,3.2,1.3,'Append\nload scaler/p95 đóng băng\nKhông fit lại'),
        'db':(8.5,1,3,1.3,'PostgreSQL\n1402 ảnh + 1402 vector\nfeature_version'),
    },[('src','pre',''),('pre','png',''),('pre','raw',''),('raw','fit','rebuild'),('raw','append','append'),('fit','db',''),('append','db','')],'Chuẩn bị gallery — 5 file lỗi được ghi nhận, không tạo vector giả')
    diagram('query_flow.png',{
        'img':(.3,6.5,3,1.1,'Upload bytes\nMIME + ≤15 MiB + decode'),
        'pre':(4.5,6.5,3,1.1,'EXIF → YOLO → mask\nquality q → crop/pad 224²'),
        'raw':(8.5,6.5,3,1.1,'7 descriptor raw\nLBP query = 28 số 0'),
        'z':(8.5,3.6,3,1.2,'Load scaler sẵn\nChỉ transform\nquery vector 3565D'),
        'gallery':(.3,3.6,3,1.2,'SELECT + JOIN\nWHERE feature_version\nTải 1402 vector về Python'),
        'dist':(4.5,3.6,3,1.2,'χ² histogram; L2 số\nGộp C/T/S → chia p95\nclip [0,1]'),
        'rank':(4.5,.6,3,1.2,'W(q); S = 1 − D\nSort toàn bộ; lấy 5\nMetadata không vào score'),
        'view':(8.5,.6,3,1.2,'JSON / HTML\nẢnh gốc + mask + PNG\n5 ảnh, S và điểm nhóm'),
    },[('img','pre',''),('pre','raw',''),('raw','z',''),('z','dist',''),('gallery','dist',''),('dist','rank',''),('rank','view','')],'Truy vấn online — không fit, không classifier, không ANN')
    diagram('erd.png',{
        'images':(.2,2,4.5,4.8,'images\n────────────────────────\nid INTEGER PK\nfile_name VARCHAR(512) NOT NULL\nfile_path VARCHAR(2048) UNIQUE\nprocessed_path VARCHAR(2048)\nspecies VARCHAR(255) NULL\nwidth, height INTEGER\ncreated_at TIMESTAMPTZ'),
        'features':(7.2,2,4.5,4.8,'image_features\n────────────────────────\nid INTEGER PK\nimage_id INTEGER FK UNIQUE\ncolor_vector REAL[] NOT NULL\ntexture_vector REAL[] NOT NULL\nshape_vector REAL[] NOT NULL\nfeature_version VARCHAR(32)\ncreated_at TIMESTAMPTZ'),
    },[('images','features','1 → 0..1\nFK ON DELETE CASCADE')],'ERD kiểm tra từ PostgreSQL — không có pgvector/JSONB',size=(12,6))
    def rgb(x):return cv2.cvtColor(x[:,:,:3],cv2.COLOR_BGR2RGB)
    def foreground(im,m):
        v=rgb(im).copy();v[~m]=[245,245,245];return v
    fig,axs=plt.subplots(1,4,figsize=(13,3.6))
    for ax,im,title in zip(axs,[rgb(a['original']),a['selected_mask'],a['cleaned_mask'],foreground(a['image'],a['mask'])],['Ảnh truy vấn / EXIF','YOLO mask được chọn','Mask sau open → close','Crop + resize/pad 224×224']):
        ax.imshow(im,cmap='gray');ax.set_title(title);ax.axis('off')
    save(fig,'query_preprocessing.png')
    for name,im in [('query_original.png',rgb(a['original'])),('query_processed.png',foreground(a['image'],a['mask'])),('query_mask.png',a['mask'])]:
        plt.imsave(FIG/name,im,cmap='gray')
    fig,axs=plt.subplots(2,1,figsize=(11,5.5))
    s=t['color']['stages'][0];axs[0].plot(s['weighted_counts'],color='black',label='Đếm có trọng số');axs[0].plot(s['smoothed_counts'],color='gray',label='Sau làm trơn Hue');axs[0].legend();axs[0].set(xlabel='Bin Global HSV (0..287)',ylabel='Tổng trọng số')
    for r in range(3):axs[1].plot(t['color']['stages'][r+1]['normalized'],label=f'Vùng {r}',color=str(.15+.3*r),linestyle=['-','--',':'][r])
    axs[1].legend();axs[1].set(xlabel='Bin HSV trong vùng (0..71)',ylabel='Tỷ lệ sau L1')
    save(fig,'color_stages.png')
    fig,axs=plt.subplots(1,4,figsize=(12,3))
    for ax,d in zip(axs,t['glcm']['directions']):
        p=ax.imshow(d['matrix'],cmap='Greys',origin='upper');ax.set_title(f'δ=({d["dy"]},{d["dx"]})');ax.set_xlabel('Mức j');ax.set_ylabel('Mức i')
    fig.colorbar(p,ax=list(axs),shrink=.7,label='Xác suất cặp')
    save(fig,'glcm_matrices.png')
    fig,axs=plt.subplots(2,3,figsize=(10,6))
    for col,j in enumerate([0,7,14]):
        d=t['gabor']['filters'][j];wl=d['wavelength'];sigma=.56*wl;k=d['kernel_size'];theta=d['orientation']
        kernel=cv2.getGaborKernel((k,k),sigma,theta,wl,gamma=.5,psi=0,ktype=cv2.CV_32F);kernel-=kernel.mean();kernel/=np.sqrt((kernel*kernel).sum())+1e-8
        axs[0,col].imshow(kernel,cmap='gray');axs[0,col].set_title(f'λ={wl:g}, θ={theta*180/np.pi:g}°, K={k}')
        axs[1,col].imshow(a['gabor_responses'][j],cmap='gray');axs[1,col].set_title(f'|filter2D|; Mean={d["mean"]:.5f}')
        for row in range(2):axs[row,col].axis('off')
    save(fig,'gabor_kernels_responses.png')
    fig,axs=plt.subplots(1,2,figsize=(10,4.8))
    axs[0].imshow(a['silhouette128'],cmap='gray');axs[0].set_xticks(np.arange(-.5,128,16),minor=True);axs[0].set_yticks(np.arange(-.5,128,16),minor=True);axs[0].grid(which='minor',color='gray',lw=.7);axs[0].set_title('BBox mask 128×128; ô 16×16')
    grid=np.array(t['silhouette']['grid']);axs[1].imshow(grid,cmap='Greys',vmin=0,vmax=1);axs[1].set_title('64 occupancy values')
    for r in range(8):
        for c in range(8):axs[1].text(c,r,f'{grid[r,c]:.2f}',ha='center',va='center',fontsize=8,color='white' if grid[r,c]>.55 else 'black')
    save(fig,'silhouette_grid.png')
    fig,axs=plt.subplots(1,3,figsize=(11,3.5))
    for ax,key,title in zip(axs,['hog_sqrt','hog_magnitude','hog_visual'],['J = sqrt(gray resize160)','Độ lớn gradient','HOG visualization (thư viện)']):
        ax.imshow(a[key],cmap='gray');ax.axis('off');ax.set_title(title)
    save(fig,'hog_pipeline.png')
    fig,axs=plt.subplots(1,2,figsize=(11,3.5));h=t['hog'];axs[0].bar(np.arange(9),h['cell']['histogram'],color='gray',edgecolor='black');axs[0].set(title=f'Cell ({h["cell"]["row"]},{h["cell"]["col"]}) trước block norm',xlabel='Bin hướng k',ylabel='Tổng magnitude / 256')
    axs[1].plot(h['block']['first_norm'],'k--',label='L2 đầu');axs[1].plot(h['block']['clipped'],color='gray',label='Clip .2');axs[1].plot(h['block']['renormalized'],'k-',label='L2-Hys cuối');axs[1].legend(fontsize=8);axs[1].set(xlabel='Thành phần block 0..35',title='36 thành phần trong một block thực')
    save(fig,'hog_cell_block.png')
    fig,axs=plt.subplots(2,3,figsize=(11,7))
    axs.flat[0].imshow(foreground(a['image'],a['mask']));axs.flat[0].set_title('Query đã tiền xử lý')
    for ax,item in zip(list(axs.flat)[1:],t['top5']):
        im=cv2.imdecode(np.fromfile(item['processed_path'],dtype=np.uint8),cv2.IMREAD_UNCHANGED);ax.imshow(foreground(im,im[:,:,3]>0));ax.set_title(f'#{item["rank"]} ID={item["image_id"]}; S={item["similarity"]*100:.2f}%\n{item["species"]}',fontsize=9)
        plt.imsave(FIG/f'top{item["rank"]}_id{item["image_id"]}.png',foreground(im,im[:,:,3]>0))
    for ax in axs.flat:ax.axis('off')
    save(fig,'top5_actual.png')
    print('Rendered',len(list(FIG.glob('*.png'))),'figures')


if __name__=='__main__':main()
