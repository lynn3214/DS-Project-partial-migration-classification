"""Build complete-case candidate samples and provisional grouped fold manifests. No model fitting."""
from pathlib import Path
import hashlib
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold
OUT=Path('reports/post_proposal/phase4a'); OUT.mkdir(parents=True,exist_ok=True)

def digest(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def export(ds, df, idc, yearc, labelc, sexc, sizec, source_label, valid_labels, adult_mask=None):
    x=df.copy()
    if '_source_row' not in x.columns: x['_source_row']=range(1,len(x)+1)
    if adult_mask is not None: x=x.loc[adult_mask].copy()
    x['source_label']=x[labelc].astype(str)
    x['y']=x[labelc].map(valid_labels)
    x['_idvalid']=x[idc].notna() & x[idc].astype(str).str.strip().ne('')
    x[idc]=x[idc].astype(str)
    x['_yearvalid']=x[yearc].notna()
    x['_sexvalid']=x[sexc].notna()
    x['_sizevalid']=pd.to_numeric(x[sizec],errors='coerce').notna()
    x['_labelvalid']=x.y.notna()
    x['_dup']=x.duplicated([idc,yearc],keep='first') if x[idc].notna().all() and x[yearc].notna().all() else False
    # Sequential accounting, each row assigned its first exclusion reason.
    reason=[]
    for _,r in x.iterrows():
        reason.append('missing_id' if not r._idvalid else 'missing_year' if not r._yearvalid else 'uncertain_label' if not r._labelvalid else 'missing_sex' if not r._sexvalid else 'missing_or_invalid_size' if not r._sizevalid else 'duplicate_id_year' if r._dup else 'included')
    x['flow_reason']=reason
    included=x[x.flow_reason.eq('included')].copy()
    included[sexc]=included[sexc].astype(str)
    # Keep minimum fields only; avoids source location disclosure.
    keep=['_source_row',idc,yearc,'source_label','y',sexc,sizec]
    birdyear=included[keep].sort_values([idc,yearc,'_source_row'],kind='stable')
    one=birdyear.drop_duplicates(idc,keep='first').copy()
    flow=x.flow_reason.value_counts().to_dict()
    pd.DataFrame([{'dataset':ds,'unit':'all_adult_candidates','stage':k,'n':int(v)} for k,v in flow.items()]).to_csv(OUT/f'{ds}_{source_label}_flow.csv',index=False)
    birdyear.to_csv(OUT/f'{ds}_{source_label}_bird_year.csv',index=False)
    one.to_csv(OUT/f'{ds}_{source_label}_one_bird.csv',index=False)
    for unit,d in [('bird_year',birdyear),('one_bird',one)]:
        assert d[idc].notna().all() and d[yearc].notna().all() and d[sexc].notna().all() and pd.to_numeric(d[sizec],errors='coerce').notna().all()
        assert d.y.isin([0,1]).all()
        if unit=='one_bird': assert d[idc].is_unique
        else: assert not d.duplicated([idc,yearc]).any()
        vc=d.y.value_counts().to_dict(); summ={'dataset':ds,'rule':source_label,'unit':unit,'records':len(d),'birds':d[idc].nunique(),'migrant':vc.get(1,0),'resident':vc.get(0,0),'repeated_birds':int((d.groupby(idc).size()>1).sum()),'sha256':digest(SOURCES[ds])}
        SUMMARY.append(summ)
        if d[idc].nunique()>=5 and d.y.nunique()==2:
            diag=[]
            for nf in (3,4,5):
                try:
                    cv=StratifiedGroupKFold(n_splits=nf,shuffle=True,random_state=204)
                    splits=list(cv.split(d,d.y,d[idc]))
                    for fold,(tr,va) in enumerate(splits):
                        a,b=d.iloc[tr],d.iloc[va]; overlap=set(a[idc])&set(b[idc]); assert not overlap
                        diag.append({'dataset':ds,'rule':source_label,'unit':unit,'n_splits':nf,'fold':fold,'train_records':len(a),'valid_records':len(b),'train_birds':a[idc].nunique(),'valid_birds':b[idc].nunique(),'valid_migrant':int((b.y==1).sum()),'valid_resident':int((b.y==0).sum()),'group_overlap':len(overlap),'seed':204})
                except ValueError as e: diag.append({'dataset':ds,'rule':source_label,'unit':unit,'n_splits':nf,'error':str(e)})
            DIAGS.extend(diag)

SUMMARY=[]; DIAGS=[]
SOURCES={'RedKite':'data/raw/Red Kite/data.csv','Kestrel':'data/raw/American Kestrel/Localdata_pub.xlsx','Skylark':'data/raw/Eurasian Skylark/data+Hegemann+et+al+Partial+migration.xlsx'}
# Red Kite, row identity from immutable source order; state and age match suffix year.
r=pd.read_csv(SOURCES['RedKite'],sep=';'); r.insert(0,'surrogate_bird_id',[f'RK_ROW_{i:04d}' for i in range(1,len(r)+1)])
long=[]
for yy in range(15,21):
 for _,z in r.iterrows():
  long.append({'surrogate_bird_id':z.surrogate_bird_id,'year':2000+yy,'age':z[f'age{yy}'],'state':z[f'state{yy}'],'Sex':z.sex,'size':z['size'],'_source_row':int(z.surrogate_bird_id[-4:])})
rd=pd.DataFrame(long); adult=rd.age.eq(4)
export('RedKite',rd,'surrogate_bird_id','year','state','Sex','size','adult_alive', {1:1,2:0},adult)
# Kestrel adult spring breeding-season candidate.
k=pd.read_excel(SOURCES['Kestrel'],sheet_name='Localdata_pub'); k['date']=pd.to_datetime(k.date,errors='coerce'); k['sample_year']=k.Year
export('Kestrel',k,'band','sample_year','AssignedStrategy','Sex','WingLength','adult_spring',{'Migrant':1,'Resident':0},(k.Age.eq('Adult')&k.SeasonSampled.eq('Spring')))
# Skylark study documented adult breeding population; keep 20 and 25 separately.
s=pd.read_excel(SOURCES['Skylark'],sheet_name='raw data all post winter'); s['date']=pd.to_datetime(s.date,errors='coerce'); s['sample_year']=s.year
for label,rule in [('assignment_20','rule20'),('assignment_25','rule25')]:
 export('Skylark',s,'ring','sample_year',label,'sex','Tarsus_short',rule,{'migrant':1,'resident':0},s.year.between(2006,2009))
pd.DataFrame(SUMMARY).to_csv(OUT/'candidate_summary.csv',index=False); pd.DataFrame(DIAGS).to_csv(OUT/'fold_feasibility_provisional.csv',index=False)
print(pd.DataFrame(SUMMARY).to_string(index=False)); print('provisional fold rows',len(DIAGS))
