from pathlib import Path
PROJECT_ID='clinical-trail-analysis'
DATASET_ID='Clinical_trail_dashboard'
LOCATION='US'
ANALYTICS_VIEW=f'{PROJECT_ID}.{DATASET_ID}.vw_trial_analytics'
APP_TITLE='Clinical Trial Intelligence'
CACHE_TTL=3600
ROOT=Path(__file__).resolve().parents[2]

def table(name):
    return f'`{PROJECT_ID}.{DATASET_ID}.{name}`'
