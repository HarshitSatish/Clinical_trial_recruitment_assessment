import streamlit as st
from pathlib import Path

def apply_style():
    css=(Path(__file__).resolve().parents[1]/'assets/styles.css').read_text()
    st.markdown(f'<style>{css}</style>',unsafe_allow_html=True)

def header(section,title,subtitle):
    st.caption(f'CLINICAL INTELLIGENCE  /  {section.upper()}')
    st.title(title)
    st.caption(subtitle)

def chart(fig):
    fig.update_layout(margin=dict(l=20,r=20,t=85,b=45),height=330,
                      legend=dict(orientation='h',y=1.02,yanchor='bottom'),title_font_size=17, paper_bgcolor='#FFFFFF',plot_bgcolor='#FFFFFF',font=dict(color='#1D1D1F'),colorway=['#0071E3','#64A5E8','#34A853','#FF9F0A','#8E8E93'])
    fig.update_xaxes(showgrid=False,zeroline=False,automargin=True)
    fig.update_yaxes(zeroline=False,automargin=True,gridcolor='#E5E5E7')
    st.plotly_chart(fig,use_container_width=True,theme=None,config={'displayModeBar':False})
