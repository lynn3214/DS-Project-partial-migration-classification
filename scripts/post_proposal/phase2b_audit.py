"""Targeted eligibility audit; conditional only, no models or splits."""
from pathlib import Path
import pandas as pd
O=Path('reports/post_proposal'); O.mkdir(exist_ok=True)
r=pd.read_csv('data/raw/Red Kite/data.csv',sep=';'); r.insert(0,'surrogate_bird_id',[f'RK_ROW_{i:04d}' for i in range(1,len(r)+1)])
long=[]
for y in range(15,21):
 age=f'age{y}'; state=f'state{y}'
 for _,x in r.iterrows():
  long.append({'surrogate_bird_id':x.surrogate_bird_id,'year':2000+y,'age_code':x[age],'state':x[state]})
L=pd.DataFrame(long); adult=L.age_code.eq(4); alive=L.state.isin([1,2]); cand=L[adult&alive].copy(); cand['label']=cand.state.map({1:'Migrant',2:'Resident'})
# earliest adult-year classified; stable surrogate derived from original row order.
one=cand.sort_values(['surrogate_bird_id','year']).drop_duplicates('surrogate_bird_id')
cand.to_csv(O/'red_kite_conditional_adult_bird_year.csv',index=False); one.to_csv(O/'red_kite_conditional_one_bird.csv',index=False)
flow=[]
for y,g in L.groupby('year'):
 flow.append(dict(year=y,all_rows=len(g),age4=int(g.age_code.eq(4).sum()),adult_missing_state=int((g.age_code.eq(4)&g.state.isna()).sum()),adult_dead=int((g.age_code.eq(4)&g.state.isin([3,4,5])).sum()),eligible_alive_labeled=int((g.age_code.eq(4)&g.state.isin([1,2])).sum()),migrant=int((g.age_code.eq(4)&g.state.eq(1)).sum()),resident=int((g.age_code.eq(4)&g.state.eq(2)).sum())))
pd.DataFrame(flow).to_csv(O/'red_kite_year_flow.csv',index=False)
# Kestrel repeated label transition classification
k=pd.read_excel('data/raw/American Kestrel/Localdata_pub.xlsx',sheet_name='Localdata_pub').sort_values(['band','date'])
trans=[]
for bid,g in k.groupby('band'):
 if len(g)<2: continue
 vals=list(g.AssignedStrategy.astype(str)); definite=[v for v in vals if v in ('Resident','Migrant')]
 hasR='Resident' in vals; hasM='Migrant' in vals; hasU='Undetermined' in vals
 cls=''
 if hasR and hasM: cls='definite_RM_change'
 elif hasR and hasU: cls='resident_undetermined'
 elif hasM and hasU: cls='migrant_undetermined'
 elif len(definite)>=2: cls='stable_definite'
 else: cls='cannot_establish_definite_transition'
 trans.append(dict(band=str(bid),n_records=len(g),years='|'.join(g.Year.astype(str)),labels='|'.join(vals),category=cls))
pd.DataFrame(trans).to_csv(O/'kestrel_repeated_transition_internal.csv',index=False)
# skylark full cross-tab
s=pd.read_excel('data/raw/Eurasian Skylark/data+Hegemann+et+al+Partial+migration.xlsx',sheet_name='raw data all post winter')
pd.crosstab(s.assignment_20,s.assignment_25,dropna=False).to_csv(O/'skylark_assignment_crosstab.csv')
print('RK rows',len(r),'adult bird-years',len(cand),'unique surrogate birds',cand.surrogate_bird_id.nunique(),'one-bird',len(one),'labels',one.label.value_counts().to_dict())
print('K repeated bird categories',pd.Series([x['category'] for x in trans]).value_counts().to_dict())
print('Skylark cross-tab written')
