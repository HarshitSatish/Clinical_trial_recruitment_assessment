import streamlit as st
from services.models import load,row_input
from config.settings import ROOT
st.title('Live Anomaly Scoring')
st.warning('Descriptive research model. Site and geography features may not be available at registration.')
if not (ROOT/'models'/'outlier_bundle.pkl').exists(): st.info('Add your existing outlier_bundle.pkl and outlier_features.py to models/.'); st.stop()
b=load('outlier_bundle.pkl')
from outlier_features import prepare_features
x=row_input(list(b['cat_cols'])+list(b['num_cols']),b['cat_cols'],b['keep'])
if x is not None:
    clean=prepare_features(x,b['cat_cols'],b['num_cols'],b['keep'],b['missing'])
    score=float(-b['model'].score_samples(b['preprocessor'].transform(clean))[0]); threshold=float(b['threshold'])
    st.metric('Anomaly score',f'{score:.6f}'); st.metric('Training cutoff',f'{threshold:.6f}'); st.write('Flagged' if score>=threshold else 'Not flagged')
