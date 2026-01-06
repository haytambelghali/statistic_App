import numpy as np
import pandas as pd
from scipy import stats
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score


def calculate_statistics(data):
    """Calcule les statistiques descriptives pour chaque colonne"""
    stats_dict = {}
    for col in data.columns:
        if pd.api.types.is_numeric_dtype(data[col]):
            stats_dict[col] = {
                "Moyenne": data[col].mean(),
                "Médiane": data[col].median(),
                "Écart-type": data[col].std(),
                "Minimum": data[col].min(),
                "Maximum": data[col].max(),
                "Variance": data[col].var(),
            }
    return stats_dict


def simple_linear_regression(X, y):
    """Régression linéaire simple : y = a*x + b"""
    X_clean = X.dropna()
    y_clean = y[X_clean.index].dropna()
    
    common_index = X_clean.index.intersection(y_clean.index)
    X_clean = X_clean[common_index].values.reshape(-1, 1)
    y_clean = y_clean[common_index].values
    
    model = LinearRegression()
    model.fit(X_clean, y_clean)
    
    y_pred = model.predict(X_clean)
    r2 = r2_score(y_clean, y_pred)
    
    slope = model.coef_[0]
    intercept = model.intercept_
    
    return {
        "équation": f"y = {slope:.4f}x + {intercept:.4f}",
        "pente": slope,
        "ordonnée": intercept,
        "r2": r2,
        "X_clean": X_clean.flatten(),
        "y_clean": y_clean,
        "y_pred": y_pred,
    }


def multiple_linear_regression(X, y):
    """Régression linéaire multiple : y = b0 + b1*x1 + b2*x2 + ..."""
    data_combined = pd.concat([X, y], axis=1).dropna()
    X_clean = data_combined[X.columns].values
    y_clean = data_combined[y.name].values
    
    model = LinearRegression()
    model.fit(X_clean, y_clean)
    
    y_pred = model.predict(X_clean)
    r2 = r2_score(y_clean, y_pred)
    
    coefficients = model.coef_
    intercept = model.intercept_
    
    equation_parts = [f"{intercept:.4f}"]
    for i, col in enumerate(X.columns):
        equation_parts.append(f"{coefficients[i]:+.4f}*{col}")
    
    equation = "y = " + " ".join(equation_parts)
    
    coef_dict = {col: coef for col, coef in zip(X.columns, coefficients)}
    
    return {
        "équation": equation,
        "coefficients": coef_dict,
        "ordonnée": intercept,
        "r2": r2,
        "X_clean": X_clean,
        "y_clean": y_clean,
        "y_pred": y_pred,
    }