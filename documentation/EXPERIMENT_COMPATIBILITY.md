# Experiment Compatibility

| Experiment | Logistic | MLP | Decision Tree | Random Forest | XGBoost |
|---|---|---|---|---|---|
| FGSM | Direct gradient | Direct gradient | Unsupported direct; transfer only | Unsupported direct; transfer only | Unsupported direct; transfer only |
| PGD | Direct gradient | Direct gradient | Unsupported direct; transfer only | Unsupported direct; transfer only | Unsupported direct; transfer only |
| BIM | Direct gradient | Direct gradient | Unsupported direct; transfer only | Unsupported direct; transfer only | Unsupported direct; transfer only |
| DeepFool | Direct gradient | Direct gradient | Unsupported direct; transfer only | Unsupported direct; transfer only | Unsupported direct; transfer only |
| Universal perturbation | Direct gradient | Direct gradient | Unsupported direct; transfer only | Unsupported direct; transfer only | Unsupported direct; transfer only |
| Gray-box surrogate | Evaluation target | Evaluation target | Evaluation target | Evaluation target | Evaluation target |
| B1 oracle | Evaluated/surrogate trained | Evaluated | Evaluated | Evaluated | Evaluated |
| B2 zero-query | Evaluation target | Evaluation target | Evaluation target | Evaluation target | Evaluation target |
| Feature corruption | Supported | Supported | Supported | Supported | Supported |

Standard gradient attacks are not implemented as direct attacks for tree ensembles or XGBoost.
