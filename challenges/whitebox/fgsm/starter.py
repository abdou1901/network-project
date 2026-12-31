from pathlib import Path
import pandas as pd

SAMPLES = Path(__file__).with_name('development_samples.csv')
df = pd.read_csv(SAMPLES)
print('Loaded TEST A:', df.shape)
print('Attack success must be computed only over initially correctly classified malicious samples.')
