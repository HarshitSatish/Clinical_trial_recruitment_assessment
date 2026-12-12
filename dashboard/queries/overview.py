from queries.common import V, WHERE
KPI_QUERY=f"""SELECT COUNT(*) n, COUNTIF(flagged) risk_flags, COUNT(DISTINCT cluster) clusters, COUNTIF(at_risk=0) completed, COUNTIF(at_risk=1) stopped, COUNTIF(is_outlier=1) flagged, COUNTIF(is_outlier IN (0,1)) scored FROM {V} {WHERE}"""
OUTCOMES=f"SELECT overall_status,COUNT(*) trials FROM {V} {WHERE} GROUP BY 1"
GROUPS={field:f"SELECT {field} category,COUNT(*) trials,100*SAFE_DIVIDE(COUNTIF(at_risk=1),COUNT(*)) stop_rate FROM {V} {WHERE} GROUP BY 1 ORDER BY 1" for field in ('registration_year','phase','lead_agency_class','split')}
