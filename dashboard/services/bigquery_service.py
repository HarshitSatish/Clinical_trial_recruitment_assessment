import streamlit as st
from google.cloud import bigquery
from config.settings import PROJECT_ID, LOCATION, CACHE_TTL
@st.cache_resource
def client():
    return bigquery.Client(project=PROJECT_ID,location=LOCATION)
@st.cache_data(ttl=CACHE_TTL,show_spinner=False)
def run_query(sql, params=()):
    p=[bigquery.ArrayQueryParameter(n,t[6:-1],list(v)) if t.startswith('ARRAY<') else bigquery.ScalarQueryParameter(n,t,v) for n,t,v in params]
    return client().query(sql,job_config=bigquery.QueryJobConfig(query_parameters=p)).result().to_dataframe(create_bqstorage_client=False)
