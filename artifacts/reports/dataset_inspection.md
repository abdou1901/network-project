# Dataset Inspection Report

## NUSW-NB15_features.csv
- Shape: `49 x 4`
- Duplicate rows: 0
- Missing values: None

## UNSW-NB15_1.csv
- Shape: `700000 x 49`
- Duplicate rows: 59209
- Missing values: {'Unnamed: 47': 677785}

## UNSW-NB15_2.csv
- Shape: `700000 x 49`
- Duplicate rows: 63248
- Missing values: {'0.4': 285256, '0.5': 307038, 'Unnamed: 47': 647251}

## UNSW-NB15_3.csv
- Shape: `700000 x 49`
- Duplicate rows: 224843
- Missing values: {'Unnamed: 37': 656404, 'Unnamed: 38': 689428, 'Unnamed: 47': 542575}

## UNSW-NB15_4.csv
- Shape: `440043 x 49`
- Duplicate rows: 133325
- Missing values: {'Unnamed: 37': 406483, 'Unnamed: 38': 433411, 'Unnamed: 47': 351149}

## UNSW-NB15_LIST_EVENTS.csv
- Shape: `208 x 3`
- Duplicate rows: 0
- Missing values: {'Attack category': 1, 'Attack subcategory': 1}

## UNSW_NB15_testing-set.csv
- Shape: `175341 x 45`
- Duplicate rows: 0
- Missing values: None
- Label distribution: `{'1': 119341, '0': 56000}`

## UNSW_NB15_training-set.csv
- Shape: `82332 x 45`
- Duplicate rows: 0
- Missing values: None
- Label distribution: `{'1': 45332, '0': 37000}`

## Official files
- Training: `UNSW_NB15_training-set.csv`
- Testing: `UNSW_NB15_testing-set.csv`
- Excluded: `id`, `attack_cat`, `label`
- Binary target: `label` (0 = Normal, 1 = Attack)
