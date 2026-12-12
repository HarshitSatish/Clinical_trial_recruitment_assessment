import streamlit as st
import plotly.express as px
from components.layout import header,chart
from components.filters import filters
from services.bigquery_service import run_query
from services.models import load,row_input
from services.inference import predict
from queries.common import V,WHERE
from config.settings import table
header('Intelligence','Risk Prediction','Explore historical risk scores or estimate stoppage risk for a trial design.')
mode=st.radio('View',['Historical risk','Live prediction'],horizontal=True,label_visibility='collapsed')
if mode=='Historical risk':
    p=filters()
    d=run_query(f'SELECT COUNT(probability) n,COUNTIF(flagged) flags,AVG(probability) mean FROM {V} {WHERE}',p).iloc[0]
    a,b,c=st.columns(3); a.metric('Scored trials',f"{int(d['n']):,}"); b.metric('Flagged trials',f"{int(d['flags']):,}"); c.metric('Mean probability',f'{d["mean"]:.1%}' if d.n else '—')
    x=run_query(f'SELECT LEAST(19,CAST(FLOOR(probability*20) AS INT64)) bin,COUNT(*) trials FROM {V} {WHERE} AND probability IS NOT NULL GROUP BY 1 ORDER BY 1',p)
    x['Probability band']=x.bin.map(lambda n:f'{n*5}–{(n+1)*5}%'); chart(px.bar(x,x='Probability band',y='trials',title='Predicted probability distribution'))
    f=run_query(f'SELECT feature,mean_abs_shap FROM {table("prediction_feature_importance")} ORDER BY mean_abs_shap DESC LIMIT 15')
    chart(px.bar(f.sort_values('mean_abs_shap'),x='mean_abs_shap',y='feature',orientation='h',title='Global feature importance (mean absolute SHAP)'))
    st.caption('Global importance is not filtered by cohort. Historical scores include training records and are not a performance estimate.')
    nct=st.text_input('Trial ID for saved SHAP explanation').strip().upper()
    if nct:
        cols=load('prediction_catboost.joblib'); names=cols['num_features']+cols['cat_features']
        s=run_query(f'SELECT {", ".join(names)} FROM {table("prediction_shap_values")} WHERE nct_id=@id LIMIT 2',(('id','STRING',nct),))
        if len(s)==1:
            t=s.iloc[0].rename_axis('feature').reset_index(name='SHAP'); t=t.sort_values('SHAP'); chart(px.bar(t,x='SHAP',y='feature',orientation='h',title='Saved trial-level SHAP contributions'))
        else: st.info('No unique saved explanation for this trial.')
    with st.expander('Historical peer groups'):
        st.dataframe(run_query(f'SELECT phase,primary_purpose,lead_agency_class,trials,stop_rate,vs_overall FROM {table("peer_groups")} ORDER BY trials DESC LIMIT 100'),hide_index=True)
else:
    st.caption('Research only. Site and sponsor history inputs must be available at the intended scoring date.')
    b=load('prediction_catboost.joblib'); options=load('outlier_bundle.pkl')['keep'].copy()
    options['is_multinational']=run_query(f'SELECT DISTINCT is_multinational FROM {V} WHERE is_multinational IS NOT NULL').is_multinational.tolist()
    x=row_input(b['num_features']+b['cat_features'],b['cat_features'],options,'Estimate stoppage risk')
    if x is not None:
        raw,prob,flag=predict(b,x); a,c=st.columns(2); a.metric('Calibrated probability',f'{prob:.2%}'); c.metric('Decision threshold',f'{b["threshold"]:.2%}'); st.write('Above risk threshold' if flag else 'Below risk threshold'); st.caption(f'Uncalibrated probability: {raw:.4f}')
