import streamlit as st
from components.filters import filters
from services.bigquery_service import run_query
from queries.common import V,WHERE
st.title('Clinical Trial Explorer')
p=filters(); nct=st.text_input('Exact NCT ID').strip().upper(); limit=st.selectbox('Maximum rows',[100,500,1000])
d=run_query(f'SELECT nct_id,registration_year,phase,split,overall_status,lead_sponsor_name,mesh_area,intervention_types,allocation,masking,number_of_facilities,why_stopped,anomaly_score,is_outlier,cluster,cluster_name,dist_to_center,probability,flagged FROM {V} {WHERE} AND (@nct="" OR nct_id=@nct) ORDER BY registration_year DESC,nct_id LIMIT @lim',p+(('nct','STRING',nct),('lim','INT64',limit)))
st.dataframe(d,hide_index=True,use_container_width=True); st.download_button('Export displayed records',d.to_csv(index=False),'trials.csv')
