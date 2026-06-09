import numpy as np
import pandas as pd
from typing import Union

def calculate_shannon_entropy(series: pd.Series) -> float:
    """
    Calculates the Shannon entropy of a pandas Series.
    H(X) = -Σ p(x_i) * log2(p(x_i))
    
    Low entropy means the column has fewer dominant values (good for splitting).
    High entropy means many unique values (e.g., IDs, Names - bad for splitting).
    """
    if series.empty:
        return 0.0
        
    # Calculate probabilities of each unique value
    value_counts = series.value_counts(normalize=True, dropna=False)
    
    # Calculate Shannon entropy
    entropy = -np.sum(value_counts * np.log2(value_counts + 1e-9)) # Add epsilon to avoid log(0)
    return entropy

def bin_numeric_column(series: pd.Series, bins: int = 5, strategy: str = 'quantile') -> pd.Series:
    """
    Bins a continuous numeric column into categorical buckets.
    This allows entropy calculation on numeric data.
    """
    if series.empty:
        return series
        
    # Drop NAs for binning calculation, though we'll keep them in the output
    valid_data = series.dropna()
    if valid_data.empty or len(valid_data.unique()) <= bins:
        return series.astype(str) # Already has few enough unique values
        
    try:
        if strategy == 'quantile':
            # qcut divides into equal-sized buckets (based on distribution)
            binned = pd.qcut(series, q=bins, duplicates='drop')
        elif strategy == 'uniform':
            # cut divides into equal-width buckets (based on value range)
            binned = pd.cut(series, bins=bins)
        else:
            raise ValueError(f"Unknown binning strategy: {strategy}")
            
        return binned.astype(str)
    except Exception as e:
        # Fallback if binning fails (e.g., due to highly skewed data where all quantiles are the same)
        return pd.cut(series, bins=bins).astype(str)

def get_column_entropies(df: pd.DataFrame, max_unique_ratio: float = 0.5) -> dict[str, float]:
    """
    Calculates the entropy for all valid columns in a dataframe.
    Automatically bins numeric columns.
    Skips columns that have too many unique values (e.g., IDs) based on max_unique_ratio.
    """
    entropies = {}
    total_rows = len(df)
    
    if total_rows == 0:
        return entropies
        
    for col in df.columns:
        series = df[col]
        
        # Check if it's numeric, and if it needs binning
        if pd.api.types.is_numeric_dtype(series):
            # Only bin if there are many unique values
            if series.nunique() > 10:
                series = bin_numeric_column(series)
                
        # Skip high-cardinality columns (like IDs or Names)
        # If the number of unique values is too close to total rows, it's a leaf/ID column
        unique_ratio = series.nunique() / total_rows
        if unique_ratio > max_unique_ratio:
            # We assign a very high entropy to effectively exclude it from being chosen as a split
            entropies[col] = float('inf')
            continue
            
        entropies[col] = calculate_shannon_entropy(series)
        
    return entropies
