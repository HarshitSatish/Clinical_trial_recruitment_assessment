import streamlit as st
from components.layout import apply_style
st.set_page_config(page_title='Clinical Intelligence',page_icon=':material/monitoring:',layout='wide')
apply_style()
nav=st.navigation({'Workspace':[st.Page('pages/01_Overview.py',title='Overview',icon=':material/dashboard:'),st.Page('pages/02_Explorer.py',title='Trial Explorer',icon=':material/search:'),st.Page('pages/03_Outliers.py',title='Outlier Analysis',icon=':material/scatter_plot:')], 'Intelligence':[st.Page('pages/04_Live.py',title='Anomaly Scoring',icon=':material/analytics:'),st.Page('pages/05_Prediction.py',title='Risk Prediction',icon=':material/monitoring:'),st.Page('pages/06_Clustering.py',title='Cluster Analysis',icon=':material/hub:')]})
with st.sidebar:
    st.caption('Clinical Intelligence · BigQuery')
try:
    nav.run()
except Exception as e:
    st.error(f'Unable to complete request: {e}')
