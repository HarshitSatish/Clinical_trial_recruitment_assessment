# Limitations and caveats

<!-- Clustering (03_clustering):start -->
## Clustering (03_clustering)

**Group rates, not individual risk.** "Trials in this cluster stop 20.2%
of the time" describes the group. We must not present this rate as an individual trial's risk;
it leaves out other details about that trial.

**The clusters have modest separation.** The silhouette is
0.182. We interpret it
alongside the shuffled control. The clusters describe tendencies, not distinct trial types.

**One group has weaker cohesion.** Its internal score is low, and many members sit closer
to another center. We give it a broad name and describe it with less confidence.

**We exclude the site columns based on the control results.** With these columns, shuffled
data scores higher than real data at k=3. The columns create a split that the trial data
does not support. This grouping leaves out some information about trial design.

**The cluster mix has shifted.** The largest change in cluster share between training and
test is 44%. We recommend scheduled refitting and monitoring cluster shares.

**We fit on 1999-2015 only.** We use median imputation for numeric
columns; K-means requires complete input data.

*Generated 2026-12-11*
<!-- Clustering (03_clustering):end -->
