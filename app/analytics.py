import pandas as pd

def calculate_global_metrics(df):
    """Calcule les KPIs de haut niveau."""
    total_users = df['user_id'].nunique()
    
    # Taux de Conversion (CR)
    # CR = (Somme des convertis / Nombre total de lignes) * 100
    conv_rate = (df['converted'].sum() / len(df)) * 100
    
    # Taux de Rétention (RR)
    converted_users = df[df['converted'] == True]
    ret_rate = (converted_users['is_retained'].sum() / len(converted_users)) * 100 if not converted_users.empty else 0
    
    return total_users, conv_rate, ret_rate

def get_performance_by_segment(df, segment_col='marketing_channel'):
    """Calcule le taux de conversion par segment (canal, variante, etc)."""
    perf = df.groupby(segment_col)['converted'].mean().sort_values(ascending=False) * 100
    return perf.reset_index()

def get_retention_by_variant(df):
    """Analyse la rétention par variante d'A/B Test."""
    converted_df = df[df['converted'] == True]
    return converted_df.groupby('variant')['is_retained'].mean() * 100