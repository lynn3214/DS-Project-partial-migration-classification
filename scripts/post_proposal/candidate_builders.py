"""Conditional, auditable candidate builders; never infer missing biology."""
from pathlib import Path
import pandas as pd

def red_kite_candidates(path):
    wide=pd.read_csv(path,sep=';')
    wide.insert(0,'bird_id',[f'RK_ROW_{i:04d}' for i in range(1,len(wide)+1)])
    pieces=[]
    for yy in range(15,21):
        d=wide[['bird_id','sex','size',f'age{yy}',f'state{yy}']].copy()
        d.columns=['bird_id','Sex','size','age_code','state']
        d['year']=2000+yy; d['eligibility']='CONDITIONAL: age_code 4 and same-year alive state 1/2'
        d['label']=d.state.map({1:'Migrant',2:'Resident'})
        pieces.append(d)
    long=pd.concat(pieces,ignore_index=True)
    adult=long[long.age_code.eq(4)].copy()
    eligible=adult[adult.state.isin([1,2])].copy()
    one=eligible.sort_values(['bird_id','year']).drop_duplicates('bird_id')
    return {'all_adult_statuses':adult,'adult_labeled_bird_year':eligible,'earliest_observed_adult':one}

def isotope_candidates(frame,id_col,label_col):
    """Binary-only conditional input, with excluded/uncertain row counts returned."""
    valid=frame[label_col].isin(['Migrant','Resident','migrant','resident'])
    out=frame.loc[valid].copy()
    out['y']=out[label_col].str.lower().map({'migrant':1,'resident':0})
    summary={'input_rows':len(frame),'eligible_binary_rows':len(out),'excluded_uncertain_or_missing':int((~valid).sum()),'unique_ids':int(out[id_col].nunique())}
    return out,summary
