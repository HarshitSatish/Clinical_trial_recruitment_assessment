import streamlit as st
from services.bigquery_service import run_query
from queries.common import V

def filters():
    d=run_query(f"SELECT DISTINCT COALESCE(phase,'Unknown') phase, split FROM {V}")
    y=run_query(f'SELECT MIN(registration_year) lo, MAX(registration_year) hi FROM {V}').iloc[0]
    phases=sorted(d.phase.dropna().unique().tolist()); splits=sorted(d.split.dropna().unique().tolist())
    labels={'train':'Training','val':'Validation','test':'Testing'}
    a,b,c=st.columns([1.4,1,1])
    lo,hi=a.slider('Registration year',int(y.lo),int(y.hi),(int(y.lo),int(y.hi)))
    phase=b.selectbox('Trial phase',[None]+phases,format_func=lambda x:'All phases' if x is None else x.replace('_',' ').title())
    split=c.selectbox('Dataset split',[None]+splits,format_func=lambda x:'All splits' if x is None else labels.get(x,x))
    return (('lo','INT64',lo),('hi','INT64',hi),('phases','ARRAY<STRING>',tuple(phases if phase is None else [phase])),('splits','ARRAY<STRING>',tuple(splits if split is None else [split])))
