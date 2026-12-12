# Limitations and caveats

<!-- Data, label and cohort (02_eda):start -->
## Data, label and cohort (02_eda)

**How we define the label.** We count a trial as stopped early when the registry marks it
Terminated (halted after enrolment began) or Withdrawn (halted before anyone enrolled).

**Reasons for stopping vary.** Of 44,091 stopped trials,
**31.1%** to **33.4%** mention enrolment or recruitment in their
written reason. Our best single estimate is 33.2%. Other reasons include
safety, funding, business decisions, or an already-answered research question. Trials with
no enrolment mention recruitment less often (23.2%)
than trials that began enrolling
(34.7%).

**Recent registrations are outside our cohort.** We exclude registrations after
2021 because their outcomes have not yet been recorded. This removes about 18% of
the data and leaves the tool unevaluated on the newest registrations.

**We split by date and leave gaps.** Training runs through 2015, validation through
2018, and testing starts after that. We drop one year at each boundary. 42.7% of
trials belong to sponsor-and-design groups spanning the 2015/2016 boundary. The gaps help
keep near-copies of test cases out of the training data.

**The base rate varies across slices:** 0.1504 in training,
0.1596 in validation, and
0.1667 in testing. PR-AUC changes with the base
rate, so we compare scores as multiples of the base rate.

**Some missing values carry information.** We do not add missing-value flags for
number_of_facilities, site_band, country_count, sponsor_prior_trial_count. A missing site count closely tracks the outcome: 13.7% of trials
with no sites recorded are Withdrawn, compared with 3.0% of trials with sites recorded.

**We could not verify 6 claims** from a single AACT snapshot. The main
uncertainty is when site counts were recorded: at registration or later. See
`reports/eda/eda_unproven_claims.csv`.

**Group rates describe groups.** Every rate in this project summarizes a set of trials.
We do not apply a group's rate to an individual trial, since it leaves out other details
about that trial.

*Generated 2026-12-11*
<!-- Data, label and cohort (02_eda):end -->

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

<!-- Prediction model (04_prediction):start -->
## Prediction model (04_prediction)

**Use the score to rank trials for review.** At the chosen cut-off of 0.225,
we flag about 18% of trials. Of those,
45%
stop. Most flagged trials complete normally. We use the score to prioritize review, not
to judge an individual trial.

**Site data affects the score.** With the site columns, the model scores
0.4838 on test
(2.90x the
base rate). Removing them lowers validation PR-AUC by
0.0768. The EDA could not determine
whether site counts were recorded at registration or added later. We report the lower
score as the defensible estimate and the higher score as an upper bound.

**Sponsor history is the model’s strongest signal.** `sponsor_prior_stop_rate` ranks
first. We make clear that the model relies substantially on who runs the trial, as well
as trial design.

**Compare scores by base-rate lift.** Validation and test have different base rates.
We compare each slice’s PR-AUC with its base rate.

**The test period covers two pandemic years.** Clinical research in 2020 and 2021 may
differ from other periods. Most of the model’s training data predates COVID.

**New sponsors provide less information.** When the sponsor lookup has no history for a
sponsor, the model handles the missing feature natively. It then has less information
than it had during testing.

**We fitted the model once, on 1999–2018 data.** It does not retrain automatically.
We use the drift checks in notebook 03 to identify when it needs refitting.

*Generated 2026-12-11*
<!-- Prediction model (04_prediction):end -->
