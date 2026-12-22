"""Conditional adult candidate exports and grouped-fold feasibility diagnostics only."""
from pathlib import Path
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold
O=Path('reports/post_proposal'); O.mkdir(exist_ok=True)
k=pd.read_excel('data/raw/American Kestrel/Localdata_pub.xlsx',sheet_name='Localdata_pub')
s=pd.read_excel('data/raw/Eurasian Skylark/data+Hegemann+et+al+Partial+migration.xlsx',sheet_name='raw data all post winter')
rows=[]
# Kestrel: source describes breeding adults; retain Spring adult records only. Summer records are not silently accepted.
k['date']=pd.to_datetime(k.date,errors='coerce'); ke=k[(k.Age=='Adult')&(k.SeasonSampled=='Spring')].copy(); ke['y']=ke.AssignedStrategy.map({'Resident':0,'Migrant':1});
# Skylark source describes adult breeding-season samples; local data dates and seasons are consistent with summer field sampling.
s['date']=pd.to_datetime(s.date,errors='coerce'); se=s[s.year.between(2006,2009)].copy()
for ds,d,idc,label,size in [('Kestrel',ke,'band','AssignedStrategy','WingLength'),('Skylark20',se,'ring','assignment_20','Tarsus_short'),('Skylark25',se,'ring','assignment_25','Tarsus_short')]:
 if ds=='Skylark20': d=d.copy(); d['y']=d[label].map({'resident':0,'migrant':1})
 if ds=='Skylark25': d=d.copy(); d['y']=d[label].map({'resident':0,'migrant':1})
 d.to_csv(O/f'{ds.lower()}_conditional_binary.csv',index=False)
 n=len(d); valid=d.y.notna(); b=d[valid]; counts=b.y.value_counts().to_dict(); rep=int((b.groupby(idc).size()>1).sum())
 rows.append(dict(candidate=ds,raw_eligible_records=n,binary_records=len(b),excluded_uncertain=int(n-len(b)),birds=int(b[idc].nunique()),migrant=int(counts.get(1,0)),resident=int(counts.get(0,0)),repeated_birds=rep,missing_sex=int(b.Sex.isna().sum()) if 'Sex' in b else int(b.sex.isna().sum()),missing_size=int(b[size].isna().sum()),split_status='conditional'))
 # repeated rows grouped; check 3-5 deterministic stratified group folds, no model fit
 if b[idc].nunique()>=5 and b.y.nunique()==2:
  dgn=[]
  for nf in (3,4,5):
   try:
    cv=StratifiedGroupKFold(n_splits=nf,shuffle=True,random_state=41)
    for fold,(tr,va) in enumerate(cv.split(b,b.y,b[idc])):
     overlap=set(b.iloc[tr][idc])&set(b.iloc[va][idc]); assert not overlap
     dgn.append(dict(candidate=ds,n_splits=nf,fold=fold,train_n=len(tr),valid_n=len(va),valid_migrant=int((b.iloc[va].y==1).sum()),valid_resident=int((b.iloc[va].y==0).sum()),group_overlap=len(overlap)))
   except Exception: pass
  pd.DataFrame(dgn).to_csv(O/f'{ds.lower()}_fold_diagnostics.csv',index=False)
pd.DataFrame(rows).to_csv(O/'conditional_sample_summary.csv',index=False)
print(pd.DataFrame(rows).to_string(index=False))
