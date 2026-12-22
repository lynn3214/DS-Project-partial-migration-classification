#!/usr/bin/env python3
"""Read-only, non-predictive post-proposal audit summaries."""
from pathlib import Path
import pandas as pd
OUT=Path('reports/post_proposal'); OUT.mkdir(parents=True,exist_ok=True)
R=Path('data/raw/Red Kite/data.csv'); K=Path('data/raw/American Kestrel/Localdata_pub.xlsx'); S=Path('data/raw/Eurasian Skylark/data+Hegemann+et+al+Partial+migration.xlsx')
r=pd.read_csv(R,sep=';'); k=pd.read_excel(K,sheet_name='Localdata_pub'); s=pd.read_excel(S,sheet_name='raw data all post winter')
summary=[]; flows=[]; units=[]; repeat=[]; cross=[]; miss=[]
def add(ds,df,idc,label):
 summary.append(dict(dataset=ds,records=len(df),distinct_id_values=(df[idc].nunique() if idc in df.columns else 'not_available'),id_column=idc,label_column=label))
 for c in df.columns:
  if c.lower() in {'sex','size','tarsus_short','winglength','wing','birdmass','bm','assignedstrategy','assignment_20','assignment_25','state15','state16','state17','state18','state19','state20'}:
   miss.append(dict(dataset=ds,field=c,records=len(df),missing=int(df[c].isna().sum()),missing_pct=round(df[c].isna().mean()*100,2)))
def label_counts(ds,df,col):
 for val,n in df[col].value_counts(dropna=False).items(): cross.append(dict(dataset=ds,field=col,value=str(val),n=int(n)))
add('Red Kite',r,'NO_ID','state15-state20'); add('American Kestrel',k,'band','AssignedStrategy'); add('Eurasian Skylark',s,'ring','assignment_20/25')
for y in range(15,21): label_counts('Red Kite',r,'state'+str(y))
for c in ['AssignedStrategy','strategy','Resident.']: label_counts('American Kestrel',k,c)
for c in ['assignment_20','assignment_25']: label_counts('Eurasian Skylark',s,c)
ct=pd.crosstab(s.assignment_20,s.assignment_25,dropna=False)
for a,row in ct.iterrows():
 for b,n in row.items(): cross.append(dict(dataset='Skylark cross-tab 20x25',field='assignment_20 x assignment_25',value=f'{a} x {b}',n=int(n)))
def repeat_stats(ds,df,idc,yearc,labelc):
 grp=df.groupby(idc,dropna=False); multi=grp.filter(lambda x:len(x)>1); changes=grp[labelc].nunique(dropna=True)
 for bid,g in multi.groupby(idc,dropna=False): repeat.append(dict(dataset=ds,id=str(bid),n_records=len(g),years='|'.join(map(str,sorted(g[yearc].dropna().astype(str).unique()))),labels='|'.join(map(str,g[labelc].dropna().unique())),label_changes=max(0,g[labelc].nunique(dropna=True)-1)))
 units.append(dict(dataset=ds,records=len(df),birds=df[idc].nunique(),birds_repeated=int((grp.size()>1).sum()),repeated_records=len(multi),birds_with_label_variation=int((changes>1).sum())))
repeat_stats('American Kestrel',k,'band','Year','AssignedStrategy'); repeat_stats('Eurasian Skylark',s,'ring','year','assignment_20')
# Candidate sample strategies are descriptive only; no final eligibility claims.
for ds,df,idc,labelc in [('Kestrel',k,'band','AssignedStrategy'),('Skylark',s,'ring','assignment_20')]:
 first=df.sort_values(['Year' if ds=='Kestrel' else 'year','date' if ds=='Kestrel' else 'date'],na_position='last').drop_duplicates(idc,keep='first')
 for name,d in [('all_raw_records',df),('earliest_raw_record_per_id_NOT_ADULT_FILTERED',first)]:
  units.append(dict(dataset=ds+' '+name,records=len(d),birds=d[idc].nunique(),birds_repeated=0,repeated_records=0,birds_with_label_variation='not_applicable'))
  for v,n in d[labelc].value_counts(dropna=False).items(): flows.append(dict(dataset=ds,rule=name,label=str(v),n=int(n)))
pd.DataFrame(summary).to_csv(OUT/'dataset_summary.csv',index=False); pd.DataFrame(flows).to_csv(OUT/'sample_counts.csv',index=False); pd.DataFrame(units).to_csv(OUT/'analysis_unit_comparison.csv',index=False); pd.DataFrame(repeat).to_csv(OUT/'repeated_observations.csv',index=False); pd.DataFrame(cross).to_csv(OUT/'label_cross_tabs.csv',index=False); pd.DataFrame(miss).to_csv(OUT/'predictor_missingness.csv',index=False)
print('Wrote six descriptive audit CSVs; no filtering/model/splits performed.')
