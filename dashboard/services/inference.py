import joblib
import pandas as pd
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'models'))
from outlier_features import prepare_features

def load_bundle(name):
    return joblib.load(ROOT/'models'/name)

def anomaly(b,x):
    clean=prepare_features(x,b['cat_cols'],b['num_cols'],b['keep'],b['missing'])
    return float(-b['model'].score_samples(b['preprocessor'].transform(clean))[0])

def cluster(b,x):
    x=x[b['cat_cols']+b['num_cols']].copy()
    for c in b['cat_cols']:
        s=x[c].astype('string').fillna('Unknown')
        x[c]=s.where(s.isin(b['category_whitelist'][c]),'Other').astype(str)
    x[b['num_cols']]=x[b['num_cols']].apply(pd.to_numeric,errors='coerce').astype(float)
    z=b['preprocess'].transform(x)
    k=int(b['kmeans'].predict(z)[0])
    return k,b['cluster_names'][k],float(b['kmeans'].transform(z)[0,k])

def predict(b,x):
    x=x[b['num_features']+b['cat_features']].copy()
    for c in b['cat_features']:
        x[c]=x[c].astype('string').fillna(b['unknown_level']).astype(str)
    for c in b['num_features']:
        x[c]=pd.to_numeric(x[c],errors='coerce').astype(float)
        if b['use_imputation']: x[c]=x[c].fillna(b['medians'][c])
    raw=float(b['model'].predict_proba(x)[0,1])
    prob=float(b['calibrator'].predict([raw])[0])
    return raw,prob,prob>=b['threshold']
