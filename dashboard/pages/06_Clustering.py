import streamlit as st
import plotly.express as px
from components.layout import header,chart
from components.filters import filters
from services.models import load,row_input
from services.inference import cluster
from services.bigquery_service import run_query
from config.settings import table
from queries.common import V,WHERE
header('Intelligence','Cluster Analysis','Discover five clinical trial archetypes using design-only K-means.')
history,live=st.tabs(['Historical clusters','Assign a trial'])
with history:
    p=filters()
    d=run_query(f'SELECT cluster,cluster_name,COUNT(*) trials,AVG(at_risk) stop_rate,AVG(dist_to_center) mean_distance FROM {V} {WHERE} GROUP BY 1,2 ORDER BY 1',p)
    d['Archetype'] = d['cluster'].map(lambda k: f'Cluster {k}')
    fig = px.bar(d.sort_values('cluster',ascending=False),x='trials',y='Archetype',orientation='h',hover_data=['cluster_name'],text='trials',title='Cluster membership',labels={'trials':'Trials'},color_discrete_sequence=['#0071E3'])
    fig.update_traces(texttemplate='%{x:,}',textposition='outside',cliponaxis=False)
    fig.update_layout(showlegend=False)
    chart(fig)
    st.dataframe(d,hide_index=True)
    x=run_query(f'SELECT q.nct_id,q.pc1,q.pc2,m.cluster_name,m.cluster FROM {table("pca_cordinates")} q JOIN (SELECT nct_id,split,cluster_name,cluster FROM {V} {WHERE}) m ON q.nct_id=m.nct_id AND q.split=m.split ORDER BY FARM_FINGERPRINT(q.nct_id) LIMIT 6000',p)
    x['Archetype']=x['cluster'].map(lambda k:f'Cluster {k}')
    chart(px.scatter(x,x='pc1',y='pc2',color='Archetype',hover_data=['cluster_name'],hover_name='nct_id',title='PCA projection · up to 6,000 saved points',opacity=.55))
    with st.expander('Saved cluster profiles (unfiltered)'):
        st.dataframe(run_query(f'SELECT cluster,name,n,share,stop_rate,top_phase,top_sponsor,top_allocation,top_masking,top_purpose,median_arms,median_facilities,median_countries FROM {table("cluster_profile")} ORDER BY cluster'),hide_index=True)
    with st.expander('Centroid characteristics (transformed feature space)'):
        st.dataframe(run_query(f'SELECT cluster,name,num__number_of_arms,cat__allocation_RANDOMIZED,cat__phase_PHASE3,cat__lead_agency_class_INDUSTRY FROM {table("cluster_centroids")} ORDER BY cluster'),hide_index=True)
with live:
    b=load('clustering_kmeans.joblib'); x=row_input(b['cat_cols']+b['num_cols'],b['cat_cols'],b['category_whitelist'],'Assign cluster')
    if x is not None:
        k,name,distance=cluster(b,x); st.metric('Assigned cluster',str(k)); st.subheader(name); st.metric('Distance to centroid',f'{distance:.4f}'); st.caption('Distance is in transformed feature space, not a probability.')
