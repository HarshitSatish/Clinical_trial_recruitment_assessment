import streamlit as st
from components.layout import chart
import plotly.express as px
from components.filters import filters
from services.bigquery_service import run_query
from queries.common import V,WHERE
st.title('Outlier Analysis'); st.caption('Anomaly scores measure unusualness, not stoppage probability.')
p=filters(); flag={'Default (3%)':'is_outlier','1%':'is_outlier_01','3%':'is_outlier_03','5%':'is_outlier_05'}[st.selectbox('Training-derived cutoff',['Default (3%)','1%','3%','5%'])]
d=run_query(f'SELECT {flag} flagged,COUNT(*) trials,100*SAFE_DIVIDE(COUNTIF(at_risk=1),COUNT(*)) stop_rate FROM {V} {WHERE} GROUP BY 1',p); st.dataframe(d,hide_index=True,use_container_width=True); chart(px.bar(d,x='flagged',y='stop_rate',title='Historical stop rate (%)'))
for field in ['score_decile','phase','registration_year']:
    d=run_query(f'SELECT {field} category,COUNT(*) trials,100*SAFE_DIVIDE(COUNTIF({flag}=1),COUNTIF({flag} IN (0,1))) flag_rate, AVG(anomaly_score) mean_score FROM {V} {WHERE} GROUP BY 1 ORDER BY 1',p); chart(px.bar(d,x='category',y='flag_rate',title=f'Flag rate by {field} (%)'))
d=run_query(f'SELECT nct_id,phase,split,overall_status,anomaly_score FROM {V} {WHERE} AND {flag}=1 ORDER BY anomaly_score DESC,nct_id LIMIT 200',p); st.dataframe(d,hide_index=True,use_container_width=True); st.download_button('Export top flagged trials',d.to_csv(index=False),'outliers.csv')
