import sys;sys.path.insert(0,'.')
from learn.data import *
f=families();print(len(set(f.values())),'families',[ [g for g in f if f[g]==k] for k in set(f.values()) if list(f.values()).count(k)>1],'test',sorted(test_families()))
dev,test=split(real());print(len(dev),len(test))
r=pd.DataFrame([{k:c[k] for k in('name','way','charge_c','discharge_c','depth','life')}|{'cyc':np.interp(c['life'],c['efc'],c['cycles']),'q50':np.interp(50,c['efc'],c['curves'][:,0]/c['curves'][0,0]),'q100':np.interp(100,c['efc'],c['curves'][:,0]/c['curves'][0,0]),'n50':(c['efc']<=50).sum(),'n100':(c['efc']<=100).sum()} for c in dev])
print(r.describe().round(3).to_string());print(r.groupby('way').agg({'charge_c':'first','discharge_c':'first','depth':'mean','life':['mean','std'],'cyc':'mean','q100':'mean','n50':'min','n100':'min'}).round(3).to_string())
r['l']=np.log(r.life);print(r[['charge_c','discharge_c','depth','q50','q100','l']].corr(method='spearman').l)
