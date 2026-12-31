# RESULTS_VERIFICATION.md

All recalculations below use the existing CSV/JSON outputs and do not read TEST B or rerun experiments.

## White-box source aggregates

| Attack/source/epsilon | CSV recalculated mean ASR |
|---|---:|
| bim / logistic_regression / 0.25 | 0.462449 |
| bim / logistic_regression / 0.5 | 0.582458 |
| bim / multilayer_perceptron / 0.25 | 0.372651 |
| bim / multilayer_perceptron / 0.5 | 0.604924 |
| deepfool / logistic_regression / 0.02 | 0.378104 |
| deepfool / multilayer_perceptron / 0.02 | 0.499125 |
| fgsm / logistic_regression / 0.1 | 0.289534 |
| fgsm / logistic_regression / 0.25 | 0.464246 |
| fgsm / logistic_regression / 0.5 | 0.587480 |
| fgsm / multilayer_perceptron / 0.1 | 0.157214 |
| fgsm / multilayer_perceptron / 0.25 | 0.332212 |
| fgsm / multilayer_perceptron / 0.5 | 0.493673 |
| pgd / logistic_regression / 0.25 | 0.462449 |
| pgd / logistic_regression / 0.5 | 0.582458 |
| pgd / multilayer_perceptron / 0.25 | 0.377004 |
| pgd / multilayer_perceptron / 0.5 | 0.571917 |
| universal / logistic_regression / 0.5 | 0.545107 |
| universal / multilayer_perceptron / 0.5 | 0.462893 |

## Reported 0.50 epsilon cross-target averages

| Attack | Target | CSV recalculated mean ASR |
|---|---|---:|
| bim | decision_tree | 0.748525 |
| bim | logistic_regression | 0.995643 |
| bim | multilayer_perceptron | 0.883195 |
| bim | random_forest | 0.157992 |
| bim | xgboost | 0.183102 |
| fgsm | decision_tree | 0.772261 |
| fgsm | logistic_regression | 0.996725 |
| fgsm | multilayer_perceptron | 0.776558 |
| fgsm | random_forest | 0.068283 |
| fgsm | xgboost | 0.089056 |
| pgd | decision_tree | 0.677248 |
| pgd | logistic_regression | 0.997821 |
| pgd | multilayer_perceptron | 0.879195 |
| pgd | random_forest | 0.151702 |
| pgd | xgboost | 0.179970 |
| universal | decision_tree | 0.539699 |
| universal | logistic_regression | 0.997821 |
| universal | multilayer_perceptron | 0.755537 |
| universal | random_forest | 0.075157 |
| universal | xgboost | 0.151786 |

## Feature corruption

The 0.50 intensity CSV rows can be cross-checked directly in `../raw_results/feature_corruption/feature_corruption_results.csv`. No value was recalculated from TEST B or private data.

## Surrogate transfer

```text
experiment,threat_model,surrogate_family,target_model,number_of_samples,initially_detected_malicious,successful_evasions,transfer_success_rate,epsilon,random_seed,target_queries
graybox,GRAY-BOX,logistic_regression,xgboost,2000,1173,170,0.14492753623188406,0.5,42,0
graybox,GRAY-BOX,logistic_regression,random_forest,2000,1171,135,0.11528608027327071,0.5,42,0
graybox,GRAY-BOX,logistic_regression,multilayer_perceptron,2000,1167,932,0.7986289631533847,0.5,42,0
graybox,GRAY-BOX,logistic_regression,decision_tree,2000,1145,1000,0.8733624454148472,0.5,42,0
graybox,GRAY-BOX,logistic_regression,logistic_regression,2000,1092,1092,1.0,0.5,42,0
b2_zero_query,BLACK-BOX B2,logistic_regression,xgboost,2000,1173,170,0.14492753623188406,0.5,42,0
b2_zero_query,BLACK-BOX B2,logistic_regression,random_forest,2000,1171,135,0.11528608027327071,0.5,42,0
b2_zero_query,BLACK-BOX B2,logistic_regression,multilayer_perceptron,2000,1167,932,0.7986289631533847,0.5,42,0
b2_zero_query,BLACK-BOX B2,logistic_regression,decision_tree,2000,1145,1000,0.8733624454148472,0.5,42,0
b2_zero_query,BLACK-BOX B2,logistic_regression,logistic_regression,2000,1092,1092,1.0,0.5,42,0
```

## B1

### Hard-label
```text
experiment,threat_model,oracle_mode,target_model,query_budget,unique_queried_samples,surrogate_agreement,number_of_samples,initially_detected_malicious,successful_evasions,transfer_success_rate,epsilon,random_seed
b1_hard,BLACK-BOX B1,hard,logistic_regression,500,500,0.964,2000,1092,1091,0.9990842490842491,0.5,42
b1_hard,BLACK-BOX B1,hard,logistic_regression,1000,1000,0.965,2000,1092,1091,0.9990842490842491,0.5,42
b1_hard,BLACK-BOX B1,hard,logistic_regression,2000,2000,0.9575,2000,1092,1091,0.9990842490842491,0.5,42
```

### Score-based
```text
experiment,threat_model,oracle_mode,target_model,query_budget,unique_queried_samples,surrogate_agreement,number_of_samples,initially_detected_malicious,successful_evasions,transfer_success_rate,epsilon,random_seed
b1_score,BLACK-BOX B1,score,logistic_regression,500,500,0.944,2000,1092,1090,0.9981684981684982,0.5,42
b1_score,BLACK-BOX B1,score,logistic_regression,1000,1000,0.934,2000,1092,1091,0.9990842490842491,0.5,42
b1_score,BLACK-BOX B1,score,logistic_regression,2000,2000,0.9385,2000,1092,1091,0.9990842490842491,0.5,42
```

**Status:** Raw aggregate values match source CSVs. B1 surrogate-agreement figures are training-query agreement estimates, not independent held-out agreement estimates; see methodology audit.
