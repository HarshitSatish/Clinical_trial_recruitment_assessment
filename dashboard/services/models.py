import sys,pickle
import pandas as pd
import streamlit as st
from config.settings import ROOT
FORBIDDEN={'nct_id','split','at_risk','overall_status','why_stopped','duration_days','start_year','lead_sponsor_name'}
from services.inference import load_bundle
load=st.cache_resource(load_bundle)

def row_input(cols, cats, options=None, action='Analyze trial design'):
    if set(cols)&FORBIDDEN: raise ValueError('Model includes reporting-only fields; review training contract.')
    options=options or {}
    groups={
        'Trial design': ['phase','allocation','masking','intervention_model','primary_purpose','number_of_arms','has_dmc','intervention_types','intervention_count','mesh_area','condition_count'],
        'Participant eligibility': ['gender','healthy_volunteers','min_age_years','max_age_years','criteria_length','age_population','has_upper_age_limit'],
        'Sponsor and operations': ['lead_agency_class','collaborator_count','sponsor_prior_stop_rate','sponsor_prior_trial_count','number_of_facilities','site_band','has_us_facility','country_count','is_multinational']}
    labels={'min_age_years':'Minimum age (years)','max_age_years':'Maximum age (years)','has_dmc':'Data monitoring committee','criteria_length':'Eligibility criteria length','mesh_area':'MeSH area','has_us_facility':'US facility','sponsor_prior_stop_rate':'Sponsor prior stop rate (0–1)'}
    used=set().union(*map(set,groups.values())); groups['Additional characteristics']=[c for c in cols if c not in used]
    with st.form('inputs',border=False):
        vals={}
        for group,fields in groups.items():
            fields=[c for c in fields if c in cols]
            if not fields: continue
            with st.container(border=True):
                st.subheader(group)
                for i in range(0,len(fields),2):
                    for col,c in zip(st.columns(2),fields[i:i+2]):
                        label=labels.get(c,c.replace('_',' ').capitalize())
                        with col:
                            if c in cats:
                                choices=sorted(set(str(v) for v in options.get(c,[]) if v is not None))
                                vals[c]=st.selectbox(label,[None]+choices,format_func=lambda v:'Not specified' if v is None else v,key='feature_'+c,accept_new_options=True) if choices else (st.text_input(label,key='feature_'+c) or None)
                            else:
                                count=(c.endswith('_count') or c in {'number_of_arms','number_of_facilities','criteria_length'}) and c!='sponsor_prior_trial_count'
                                vals[c]=st.number_input(label,min_value=0 if count else 0.0,max_value=1.0 if c=='sponsor_prior_stop_rate' else None,value=None,step=1 if count else 0.1,key='feature_'+c)
        submitted=st.form_submit_button(action,type='primary',use_container_width=True)
    if not submitted: return None
    lo,hi=vals.get('min_age_years'),vals.get('max_age_years')
    if lo is not None and hi is not None and lo>hi:
        st.error('Minimum age cannot exceed maximum age.'); return None
    frame = pd.DataFrame([vals], columns=cols)
    for c in cols:
        if c not in cats:
            frame[c] = pd.to_numeric(frame[c], errors='coerce').astype('float64')
    return frame

