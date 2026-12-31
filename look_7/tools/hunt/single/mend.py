"""made pictures of the first half with three mends: 0.085 x the fine detail of the upper picture taken off; blur along the rows of 0.45 px; greys above the 99th percentile worth 0.75"""
import sys,os; sys.path.insert(0,'/dev/shm/d/hunt/work_single')
from vessel_numbers import *
H='/dev/shm/d/hunt/'; O=H+'work_single/mended/'; os.makedirs(O,exist_ok=True)
for i in range(1,25,2):
    I=load(f'{H}made/{i:02d}_deep.png'); U_=load(f'{H}made/{i:02d}_upper.png'); h=nd.gaussian_filter(U_,.8)-nd.gaussian_filter(U_,4.)
    J=nd.gaussian_filter1d(np.clip(I-.085*h,0,None),.45,axis=1,mode='nearest'); v=np.percentile(J,99); J=np.where(J>v,v+.75*(J-v),J); J*=np.percentile(I,99)/v
    Image.fromarray(np.clip(np.round(J),0,255).astype(np.uint8)).save(f'{O}{i:02d}_deep.png'); Image.fromarray(U_.astype(np.uint8)).save(f'{O}{i:02d}_upper.png')
print('written',len(os.listdir(O)))
