# Model Comparison

|   accuracy |   precision |   recall |       f1 |   macro_f1 |   false_positive_rate |   false_negative_rate |   roc_auc |   pr_auc | model                 |   training_seconds |
|-----------:|------------:|---------:|---------:|-----------:|----------------------:|----------------------:|----------:|---------:|:----------------------|-------------------:|
|   0.977409 |    0.985699 | 0.973088 | 0.979353 |   0.977207 |             0.0172973 |             0.0269118 |  0.997559 | 0.998131 | xgboost               |               2.52 |
|   0.970283 |    0.983466 | 0.962206 | 0.97272  |   0.970044 |             0.0198198 |             0.0377941 |  0.996243 | 0.997103 | random_forest         |               1.33 |
|   0.962996 |    0.970758 | 0.961765 | 0.966241 |   0.962651 |             0.0354955 |             0.0382353 |  0.993742 | 0.995324 | multilayer_perceptron |              36.75 |
|   0.958785 |    0.971801 | 0.952794 | 0.962204 |   0.958445 |             0.0338739 |             0.0472059 |  0.991361 | 0.991538 | decision_tree         |               0.97 |
|   0.921781 |    0.947805 | 0.907941 | 0.927445 |   0.921302 |             0.0612613 |             0.0920588 |  0.978481 | 0.984005 | logistic_regression   |               5.12 |
|   0.915789 |    0.945682 | 0.898676 | 0.92158  |   0.915328 |             0.0632432 |             0.101324  |  0.978222 | 0.98381  | linear_svm            |               4.96 |

## Selection
- Selected (validation macro-F1 primary): xgboost, random_forest, multilayer_perceptron, decision_tree, logistic_regression
- Excluded: linear_svm
- Exclusion reason: lowest validation macro-F1 in this executed comparison.
- Selection occurred before any private TEST B evaluation.
