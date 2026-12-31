import re

# Read the file
with open(r'c:\Users\Slava\Documents\tsapy\l13_spectral.qmd', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace the YAML header
old_yaml = r'''---
output: html_document
editor_options:
    chunk_output_type: console
---'''

new_yaml = '''---
title: "Spectral Analysis"
format: html
jupyter: python3
---'''

content = content.replace(old_yaml, new_yaml)

# Replace the R setup chunk
old_setup = r'''```{r, echo=FALSE}
library(dplyr)
library(ggplot2)
library(patchwork)
options(digits = 3)
theme_set(theme_light())
```'''

new_setup = '''```{python}
#| echo: false
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import signal, stats
from statsmodels.graphics.tsaplots import plot_acf, plot_pacf
import warnings
warnings.filterwarnings('ignore')

# Set display options
np.set_printoptions(precision = 3, suppress = True)
pd.set_option('display.precision', 3)

# Set plotting style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (10, 6)
```'''

content = content.replace(old_setup, new_setup)

# Write back
with open(r'c:\Users\Slava\Documents\tsapy\l13_spectral.qmd', 'w', encoding='utf-8') as f:
    f.write(content)

print("Updated l13_spectral.qmd header")
