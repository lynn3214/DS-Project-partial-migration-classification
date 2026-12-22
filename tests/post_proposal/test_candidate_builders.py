import pandas as pd
from scripts.post_proposal.candidate_builders import isotope_candidates
from scripts.post_proposal.phase4b_helpers import earliest_complete, redkite_surrogate_ids

def test_stable_redkite_surrogates():
 a=redkite_surrogate_ids(3); b=redkite_surrogate_ids(3)
 assert a==b==['RK_ROW_0001','RK_ROW_0002','RK_ROW_0003']

def test_earliest_complete_after_eligibility_and_chronological_sort():
 d=pd.DataFrame({'bird':['b','a','a','b'],'year':[2020,2021,2019,2018],'eligible':[1,1,1,0],'y':[1,0,1,0],'Sex':['M']*4,'size':[1.,2.,3.,4.]})
 got=earliest_complete(d,'bird','year',['Sex','size'])
 assert got[['bird','year']].values.tolist()==[['a',2019],['b',2020]]

def test_uncertain_labels_excluded_without_mapping():
 d=pd.DataFrame({'id':['a','b','c'],'lab':['Resident','Migrant','Unknown']})
 got,info=isotope_candidates(d,'id','lab')
 assert len(got)==2 and info['excluded_uncertain_or_missing']==1
