import streamlit as st
import plotly.express as px
from components.layout import header,chart
from components.filters import filters
from services.bigquery_service import run_query
from queries.overview import KPI_QUERY,OUTCOMES,GROUPS
header('Workspace','Executive Overview','Understand clinical trial outcomes at a glance.')
with st.container(border=True):
    p=filters()
d=run_query(KPI_QUERY,p).iloc[0]
if not d.n:
    st.info('No trials match these filters.'); st.stop()
a,b,c,dcol=st.columns(4)
a.metric('Total trials',f'{int(d.n):,}')
b.metric('Completed',f'{int(d.completed):,}')
c.metric('Stopped',f'{int(d.stopped):,}')
dcol.metric('Anomalies',f'{int(d.flagged):,}')
a,b=st.columns(2)
a.metric('Stop rate',f'{d.stopped/d.n:.2%}')
b.metric('Anomaly rate',f'{d.flagged/d.scored:.2%}' if d.scored else 'N/A')
a,b=st.columns(2)
a.metric('Predicted high risk',f'{int(d.risk_flags):,}')
b.metric('Trial archetypes',f'{int(d.clusters):,}')
st.subheader('Cohort at a glance')
a,b=st.columns([1,1.5])
with a:
    chart(px.pie(run_query(OUTCOMES,p),names='overall_status',values='trials',hole=.72,title='Trial outcomes',color='overall_status',color_discrete_map={'COMPLETED':'#0071e3','TERMINATED':'#ff9f0a','WITHDRAWN':'#a1a1aa'}))
with b:
    x=run_query(GROUPS['registration_year'],p)
    chart(px.bar(x,x='category',y='trials',title='Annual registrations',labels={'category':'Registration year','trials':'Trials'},color_discrete_sequence=['#0071e3']))
    st.caption('2016 and 2019 are excluded from the cohort.')
st.subheader('Outcome patterns')
a,b=st.columns(2)
with a:
    chart(px.line(x,x='category',y='stop_rate',markers=True,title='Historical stop rate (%)',labels={'category':'Year','stop_rate':'Stop rate (%)'},color_discrete_sequence=['#0071e3']))
with b:
    chart(px.bar(run_query(GROUPS['split'],p),x='category',y='stop_rate',title='Stop rate by split (%)',color_discrete_sequence=['#0071e3']))
a,b=st.columns(2)
for col,field,title in [(a,'phase','Trial phase'),(b,'lead_agency_class','Sponsor class')]:
    with col:
        x=run_query(GROUPS[field],p)
        chart(px.bar(x.sort_values('trials'),y='category',x='trials',orientation='h',title=title,color_discrete_sequence=['#0071e3'],hover_data=['stop_rate']))
st.caption('Historical completed, terminated and withdrawn trials · Google BigQuery · Not a prospective risk estimate.')
