from config.settings import ANALYTICS_VIEW
V=f'`{ANALYTICS_VIEW}`'
WHERE="WHERE registration_year BETWEEN @lo AND @hi AND COALESCE(phase,'Unknown') IN UNNEST(@phases) AND split IN UNNEST(@splits)"
