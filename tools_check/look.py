import glob,os,numpy as np,pandas as pd
r=[]
for f in glob.glob('x/capacity_fade/*/*.csv'):
    d=pd.read_csv(f);q=d.Capacity.values/d.Capacity.values[0];t=d.Time.values
    b=np.where(d.Capacity.values<0.2)[0]
    q3=np.interp(3,t,q)
    r.append((os.path.basename(f)[:-4],len(d),d.Capacity[0],t[-1],q[-1],t[b[0]] if len(b) else np.nan,q3))
r=pd.DataFrame(r,columns='cell n q0 tend qend life q3'.split());print(r.describe());print((r.life.isna()).sum(),(r.life<3).sum());print(r[r.life.isna()].to_string())
f=pd.read_csv(glob.glob('x/Q_interpolated/*/G20C1.csv')[0],header=None);print(f.shape,f.iloc[[0,250,500,750,999],:5]);print(pd.read_csv(glob.glob('x/capacity_fade/*/G20C1.csv')[0]).head(8))
