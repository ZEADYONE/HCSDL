"""A4-sized scientific figures, black/white functional diagrams and actual queries."""
from pathlib import Path
import os,json
OUT=Path(__file__).resolve().parents[1];OLD=OUT.parent/'chuong_3_4_20261203'
os.environ['MPLCONFIGDIR']=str(OUT/'tools/mplcache')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib import font_manager
import numpy as np
import cv2
for p in Path('C:/Windows/Fonts').glob('times*.ttf'):font_manager.fontManager.addfont(str(p))
plt.rcParams.update({'font.family':'Times New Roman','font.size':13,'figure.dpi':180,'mathtext.fontset':'stix'})
FIG=OUT/'figures';FIG.mkdir(exist_ok=True)


def save(fig,name):
    fig.savefig(FIG/name,dpi=240,bbox_inches='tight',facecolor='white',pad_inches=.06);plt.close(fig)
def chart(height):
    f,ax=plt.subplots(figsize=(6.7,height));f.subplots_adjust(left=.02,right=.98,top=.98,bottom=.02);ax.set(xlim=(0,6.7),ylim=(0,height));ax.axis('off');return f,ax
def box(ax,x,y,w,h,label,size=13):
    ax.add_patch(Rectangle((x,y),w,h,facecolor='white',edgecolor='black',lw=1))
    ax.text(x+w/2,y+h/2,label,ha='center',va='center',fontsize=size,linespacing=1.15)
def arrow(ax,p,q,label='',size=12):
    ax.annotate('',xy=q,xytext=p,arrowprops=dict(arrowstyle='->',color='black',lw=1))
    if label:ax.text((p[0]+q[0])/2+.08,(p[1]+q[1])/2,label,ha='left',va='center',fontsize=size,bbox=dict(facecolor='white',edgecolor='none',pad=.4))
def vertical(name,steps,labels):
    height=len(steps)*1.03+.15;fig,ax=chart(height)
    for i,label in enumerate(steps):
        y=height-.8-i*1.03;box(ax,1.25,y,3.9,.64,label)
        if i:arrow(ax,(3.2,y+1.03),(3.2,y+.64),labels[i-1])
    save(fig,name)
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def bgr(path):return cv2.imdecode(np.fromfile(path,dtype=np.uint8),cv2.IMREAD_UNCHANGED)
def shown(im,mask=None):
    if im.ndim==2:return im
    rgb=cv2.cvtColor(im[:,:,:3],cv2.COLOR_BGR2RGB)
    if mask is None and im.shape[2]==4:mask=im[:,:,3]>0
    if mask is not None:rgb[~mask]=255
    return rgb


def main():
    t=read(OLD/'QUERY_TRACE.json')
    with np.load(OLD/'evidence/query_arrays.npz') as z:a={k:z[k] for k in z.files}
    vertical('03_01_trich_xuat_luu_tru.png',['Tập ảnh thu thập','Tiền xử lý ảnh\nPhân đoạn và chuẩn hóa bố cục','Trích xuất bảy bộ đặc trưng','Chuẩn hóa các giá trị đặc trưng','Lưu vector và liên kết ảnh\ntrong cơ sở dữ liệu'],['Ảnh nguồn','Ảnh 224 × 224 và mặt nạ','Vector trước chuẩn hóa','Vector và thông tin ảnh'])
    vertical('03_02_tien_xu_ly.png',['Đọc ảnh và xác định hướng hiển thị','Phân đoạn, lựa chọn vùng chim','Làm sạch và kiểm tra mặt nạ','Cắt theo khung bao có đệm','Thu phóng giữ tỷ lệ, đặt giữa ảnh'],['Ảnh màu','Mặt nạ nhị phân','Mặt nạ sạch và chỉ số q','Ảnh, mặt nạ cùng khung cắt'])
    fig,axs=plt.subplots(2,2,figsize=(6.7,4.8))
    for ax,data,title in zip(axs.flat,[shown(a['original']),a['selected_mask'],a['cleaned_mask'],shown(a['image'],a['mask'])],['(a) Ảnh gốc','(b) Mặt nạ phân đoạn','(c) Mặt nạ sau làm sạch','(d) Ảnh chuẩn hóa 224 × 224']):
        ax.imshow(data,cmap='gray');ax.set_title(title,fontsize=13);ax.axis('off')
    fig.tight_layout();save(fig,'03_03_anh_tien_xu_ly.png')
    fig,axs=plt.subplots(2,1,figsize=(6.7,4.6));s=t['color']['stages'][0]
    axs[0].plot(s['weighted_counts'],'k-',lw=.8,label='Trước làm trơn');axs[0].plot(s['smoothed_counts'],color='.5',lw=.8,label='Sau làm trơn');axs[0].set(xlabel='Chỉ số histogram toàn cục',ylabel='Tổng trọng số');axs[0].legend(fontsize=11)
    for r in range(3):axs[1].plot(t['color']['stages'][r+1]['normalized'],color=str(.1+.3*r),ls=['-','--',':'][r],label=f'Vùng {r+1}')
    axs[1].set(xlabel='Chỉ số histogram trong vùng',ylabel='Tỷ lệ sau L1');axs[1].legend(fontsize=11);fig.tight_layout();save(fig,'03_04_mau_sac.png')
    fig,axs=plt.subplots(2,2,figsize=(6.7,5))
    for ax,d in zip(axs.flat,t['glcm']['directions']):ax.imshow(d['matrix'],cmap='Greys');ax.set_title(f'Độ lệch (dy, dx) = ({d["dy"]}, {d["dx"]})');ax.set_xlabel('Mức xám j');ax.set_ylabel('Mức xám i')
    fig.tight_layout();save(fig,'03_05_glcm.png')
    fig,axs=plt.subplots(2,3,figsize=(6.7,4.2))
    for col,j in enumerate([0,7,14]):
        d=t['gabor']['filters'][j];wl=d['wavelength'];sigma=.56*wl;k=d['kernel_size'];theta=d['orientation']
        kernel=cv2.getGaborKernel((k,k),sigma,theta,wl,gamma=.5,psi=0,ktype=cv2.CV_32F);kernel-=kernel.mean();kernel/=np.sqrt((kernel*kernel).sum())+1e-8
        axs[0,col].imshow(kernel,cmap='gray');axs[0,col].set_title(f'λ={wl:g}; θ={theta*180/np.pi:g}°')
        axs[1,col].imshow(a['gabor_responses'][j],cmap='gray');axs[1,col].set_title('Trị tuyệt đối đáp ứng')
        for row in range(2):axs[row,col].axis('off')
    fig.tight_layout();save(fig,'03_06_gabor.png')
    fig,axs=plt.subplots(1,2,figsize=(6.7,3.3));grid=np.array(t['silhouette']['grid'])
    axs[0].imshow(a['silhouette128'],cmap='gray');axs[0].set_xticks(np.arange(-.5,128,16),minor=True);axs[0].set_yticks(np.arange(-.5,128,16),minor=True);axs[0].grid(which='minor',color='.5',lw=.5);axs[0].set_title('Mặt nạ và lưới');axs[0].set_xticks([]);axs[0].set_yticks([])
    axs[1].imshow(grid,cmap='Greys',vmin=0,vmax=1);axs[1].set_title('Tỷ lệ chiếm diện tích');axs[1].set_xticks([]);axs[1].set_yticks([])
    for r in range(8):
        for c in range(8):
            v=grid[r,c];label='0' if v==0 else '1' if v==1 else f'{v:.2f}'[1:]
            axs[1].text(c,r,label,ha='center',va='center',fontsize=12,color='white' if v>.5 else 'black')
    fig.tight_layout();save(fig,'03_07_silhouette.png')
    fig,axs=plt.subplots(1,3,figsize=(6.7,2.7))
    for ax,key,title in zip(axs,['hog_sqrt','hog_magnitude','hog_visual'],['Cường độ\nsau căn bậc hai','Độ lớn\ngradient','Biểu diễn\nHOG']):ax.imshow(a[key],cmap='gray');ax.set_title(title);ax.axis('off')
    fig.tight_layout();save(fig,'03_08_hog.png')
    fig,ax=plt.subplots(figsize=(6.7,3.2));h=t['hog']['block'];ax.plot(h['first_norm'],'k--',label='L2 lần đầu');ax.plot(h['clipped'],color='.5',label='Giới hạn 0,2');ax.plot(h['renormalized'],'k-',label='L2-Hys cuối');ax.set(xlabel='Thành phần trong khối',ylabel='Giá trị');ax.legend(fontsize=12);fig.tight_layout();save(fig,'03_09_hog_block.png')
    fig,ax=chart(5.2)
    box(ax,.05,1,2.95,3.8,'ẢNH (images)\n──────────────\nid: khóa chính\nfile_name\nfile_path: duy nhất\nprocessed_path\nspecies: có thể rỗng\nwidth, height\ncreated_at',13)
    box(ax,3.75,1,2.9,3.8,'ĐẶC TRƯNG\n(image_features)\n──────────────\nid: khóa chính\nimage_id: khóa ngoại\ncolor_vector: REAL[]\ntexture_vector: REAL[]\nshape_vector: REAL[]\nfeature_version\ncreated_at',13)
    arrow(ax,(3,2.9),(3.75,2.9));ax.text(3.35,3.2,'1 : 0..1',ha='center',fontsize=12);ax.text(3.35,.55,'image_id duy nhất; liên kết tới images.id\nXóa ảnh ở tầng dữ liệu → xóa đặc trưng liên quan',ha='center',va='center',fontsize=13)
    save(fig,'03_10_erd.png')
    fig,ax=chart(4.4)
    for y,label,detail in [(3.1,'Màu sắc: 504 giá trị','Global HSV: 288  |  Spatial HSV: 216'),(1.8,'Kết cấu: 74 vị trí','LBP: 28 (không tính điểm)  |  GLCM: 10  |  Gabor: 36'),(.5,'Hình dạng: 2987 giá trị','Silhouette: 64  |  Hu: 7  |  HOG: 2916')]:
        box(ax,.1,y,6.5,1.05,label+'\n'+detail,13)
    save(fig,'03_11_to_chuc_vector.png')
    fig,ax=chart(8.5)
    left=['Tập ảnh thu thập','Tiền xử lý ảnh','Trích xuất đặc trưng','Xác định và áp dụng\ntham số chuẩn hóa','Cơ sở dữ liệu\nảnh và đặc trưng']
    right=['Ảnh truy vấn','Tiền xử lý ảnh','Trích xuất đặc trưng','Áp dụng cùng\ntham số chuẩn hóa','So sánh vector\ntruy vấn và lưu trữ','Kết hợp khoảng cách\nvà tính độ tương đồng','Sắp xếp giảm dần','Trả về 5 ảnh']
    for x,steps in [(.05,left),(3.8,right)]:
        for j,label in enumerate(steps):
            y=7.55-j*1.01;box(ax,x,y,2.85,.69,label)
            if j:arrow(ax,(x+1.425,y+1.01),(x+1.425,y+.69))
    arrow(ax,(2.9,7.55-3*1.01+.345),(3.8,7.55-3*1.01+.345));ax.text(3.35,5.02,'μ, s',ha='center',fontsize=12)
    arrow(ax,(2.9,7.55-4*1.01+.345),(3.8,7.55-4*1.01+.345));ax.text(3.35,4.02,'Vector',ha='center',fontsize=12)
    ax.text(1.5,8.35,'Chuẩn bị dữ liệu',ha='center',fontsize=13,fontweight='bold');ax.text(5.2,8.35,'Tìm kiếm ảnh',ha='center',fontsize=13,fontweight='bold')
    save(fig,'04_01_tong_the.png')
    vertical('04_02_tuong_dong_xep_hang.png',['Vector truy vấn và vector ứng viên','Khoảng cách từng bộ đặc trưng\nChi-square hoặc Euclidean','Kết hợp thành ba khoảng cách\nMàu sắc – Kết cấu – Hình dạng','Chia p95 và giới hạn trong [0,1]','Kết hợp theo trọng số hiệu dụng\nTính D và S = 1 − D','Sắp xếp S giảm dần\nChọn 5 ảnh đứng đầu'],['Cùng tham số chuẩn hóa','Bảy khoảng cách thành phần','Ba khoảng cách nhóm','Ba khoảng cách chuẩn hóa','Điểm của từng ảnh'])
    cases=read(OUT/'evidence/additional_queries.json')
    for case in cases:
        if case['status']!='ok':continue
        qimage=shown(a['image'],a['mask']) if case['case_id']=='Q1' else shown(bgr(OUT/'evidence/cases'/case['case_id']/'processed.png'))
        fig,axs=plt.subplots(2,3,figsize=(6.7,5));axs.flat[0].imshow(qimage);axs.flat[0].set_title('Ảnh truy vấn '+case['case_id'],fontsize=13)
        for ax,m in zip(list(axs.flat)[1:],case['top5']):
            ax.imshow(shown(bgr(m['processed_path'])));ax.set_title(f'#{m["rank"]} — ID {m["image_id"]}\nS = {m["similarity"]*100:.2f}%',fontsize=13)
        for ax in axs.flat:ax.axis('off')
        fig.tight_layout();save(fig,f'ket_qua_{case["case_id"]}.png')
    print('Academic figures:',len(list(FIG.glob('*.png'))))


if __name__=='__main__':main()
