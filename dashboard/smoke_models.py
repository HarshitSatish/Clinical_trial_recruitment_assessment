from services.inference import load_bundle,anomaly,cluster,predict
import pandas as pd
for name,fn in [('outlier_bundle.pkl',anomaly),('clustering_kmeans.joblib',cluster),('prediction_catboost.joblib',predict)]:
    b=load_bundle(name); cats=b.get('cat_cols',b.get('cat_features')); nums=b.get('num_cols',b.get('num_features'))
    x=pd.DataFrame([{**{c:'Unknown' for c in cats},**{c:1.0 for c in nums}}]); print(name,fn(b,x))
