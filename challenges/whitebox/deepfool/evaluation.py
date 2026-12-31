import pandas as pd
from metrics import adversarial_metrics, attack_metrics

def main():
    df = pd.read_csv('development_samples.csv')
    print('TEST A rows:', len(df))
    print('Use metrics.adversarial_metrics(y_true, clean_predictions, adversarial_predictions).')
if __name__ == '__main__':
    main()
