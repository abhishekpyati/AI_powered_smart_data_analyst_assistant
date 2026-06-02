"""
Prediction service for machine learning operations.
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
from typing import Dict, Any, List, Tuple
import joblib
import os
from pathlib import Path


class PredictionService:
    """Service for training and making predictions with ML models."""
    
    def __init__(self, model_dir: str = "./trained_models"):
        """
        Initialize prediction service.
        
        Args:
            model_dir: Directory to store trained models
        """
        self.model_dir = Path(model_dir)
        self.model_dir.mkdir(exist_ok=True)
    
    def prepare_data(
        self,
        df: pd.DataFrame,
        target_column: str,
        feature_columns: List[str]
    ) -> Tuple[np.ndarray, np.ndarray, pd.Index]:
        """
        Prepare data for model training.
        
        Args:
            df: Pandas DataFrame
            target_column: Name of target column
            feature_columns: List of feature column names
            
        Returns:
            Tuple of (X, y, feature_names)
            
        Raises:
            ValueError: If columns not found or insufficient data
        """
        # Validate columns
        if target_column not in df.columns:
            raise ValueError(f"Target column '{target_column}' not found")
        
        for col in feature_columns:
            if col not in df.columns:
                raise ValueError(f"Feature column '{col}' not found")
        
        # Select features and target
        X = df[feature_columns].copy()
        y = df[target_column].copy()
        
        # Remove rows with missing values
        valid_indices = ~(X.isnull().any(axis=1) | y.isnull())
        X = X[valid_indices].reset_index(drop=True)
        y = y[valid_indices].reset_index(drop=True)
        
        if len(X) < 10:
            raise ValueError("Not enough valid data for training (need at least 10 rows)")
        
        # Convert to numeric
        X = X.apply(pd.to_numeric, errors='coerce')
        y = pd.to_numeric(y, errors='coerce')
        
        # Remove any remaining NaN values
        valid_indices = ~(X.isnull().any(axis=1) | y.isnull())
        X = X[valid_indices].values
        y = y[valid_indices].values
        
        return X, y, df[feature_columns].columns
    
    def train_linear_regression(
        self,
        df: pd.DataFrame,
        target_column: str,
        feature_columns: List[str],
        test_size: float = 0.2,
        random_state: int = 42
    ) -> Dict[str, Any]:
        """
        Train linear regression model.
        
        Args:
            df: Pandas DataFrame
            target_column: Name of target column
            feature_columns: List of feature column names
            test_size: Fraction of data to use for testing
            random_state: Random seed for reproducibility
            
        Returns:
            Dictionary with model metrics and information
        """
        try:
            # Prepare data
            X, y, feature_names = self.prepare_data(df, target_column, feature_columns)
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=test_size, random_state=random_state
            )
            
            # Scale features
            scaler = StandardScaler()
            X_train_scaled = scaler.fit_transform(X_train)
            X_test_scaled = scaler.transform(X_test)
            
            # Train model
            model = LinearRegression()
            model.fit(X_train_scaled, y_train)
            
            # Get predictions
            y_pred_train = model.predict(X_train_scaled)
            y_pred_test = model.predict(X_test_scaled)
            
            # Calculate metrics
            r2_train = r2_score(y_train, y_pred_train)
            r2_test = r2_score(y_test, y_pred_test)
            rmse_train = np.sqrt(mean_squared_error(y_train, y_pred_train))
            rmse_test = np.sqrt(mean_squared_error(y_test, y_pred_test))
            mae_test = mean_absolute_error(y_test, y_pred_test)
            
            # Feature importance (coefficients)
            feature_importance = dict(zip(feature_names, model.coef_))
            
            return {
                "model_type": "linear_regression",
                "target_column": target_column,
                "feature_columns": list(feature_names),
                "metrics": {
                    "r2_train": float(r2_train),
                    "r2_test": float(r2_test),
                    "rmse_train": float(rmse_train),
                    "rmse_test": float(rmse_test),
                    "mae_test": float(mae_test)
                },
                "feature_importance": {k: float(v) for k, v in feature_importance.items()},
                "coefficients": {k: float(v) for k, v in feature_importance.items()},
                "intercept": float(model.intercept_),
                "training_samples": len(X_train),
                "test_samples": len(X_test),
                "model": model,
                "scaler": scaler,
                "feature_names": list(feature_names)
            }
        
        except Exception as e:
            raise ValueError(f"Error training model: {str(e)}")
    
    def save_model(self, model_data: Dict, model_id: int) -> str:
        """
        Save trained model and scaler to disk.
        
        Args:
            model_data: Dictionary containing model and scaler
            model_id: ID for the model
            
        Returns:
            Path to saved model
        """
        try:
            model_path = self.model_dir / f"model_{model_id}.joblib"
            scaler_path = self.model_dir / f"scaler_{model_id}.joblib"
            
            joblib.dump(model_data["model"], model_path)
            joblib.dump(model_data["scaler"], scaler_path)
            
            return str(model_path)
        
        except Exception as e:
            raise ValueError(f"Error saving model: {str(e)}")
    
    def load_model(self, model_id: int) -> Tuple[Any, Any]:
        """
        Load trained model and scaler from disk.
        
        Args:
            model_id: ID of model to load
            
        Returns:
            Tuple of (model, scaler)
        """
        try:
            model_path = self.model_dir / f"model_{model_id}.joblib"
            scaler_path = self.model_dir / f"scaler_{model_id}.joblib"
            
            if not model_path.exists() or not scaler_path.exists():
                raise FileNotFoundError(f"Model files for model_{model_id} not found")
            
            model = joblib.load(model_path)
            scaler = joblib.load(scaler_path)
            
            return model, scaler
        
        except Exception as e:
            raise ValueError(f"Error loading model: {str(e)}")
    
    def make_prediction(
        self,
        model_id: int,
        features: Dict[str, float],
        feature_names: List[str]
    ) -> float:
        """
        Make prediction using trained model.
        
        Args:
            model_id: ID of trained model
            features: Dictionary of feature values
            feature_names: List of feature names in correct order
            
        Returns:
            Predicted value
        """
        try:
            # Load model and scaler
            model, scaler = self.load_model(model_id)
            
            # Prepare features
            feature_values = [features[fname] for fname in feature_names]
            X = np.array(feature_values).reshape(1, -1)
            
            # Scale and predict
            X_scaled = scaler.transform(X)
            prediction = model.predict(X_scaled)[0]
            
            return float(prediction)
        
        except Exception as e:
            raise ValueError(f"Error making prediction: {str(e)}")
    
    def batch_predict(
        self,
        model_id: int,
        df: pd.DataFrame,
        feature_columns: List[str]
    ) -> List[float]:
        """
        Make batch predictions on a dataset.
        
        Args:
            model_id: ID of trained model
            df: DataFrame with features
            feature_columns: List of feature column names
            
        Returns:
            List of predictions
        """
        try:
            # Load model and scaler
            model, scaler = self.load_model(model_id)
            
            # Prepare features
            X = df[feature_columns].values
            X = X.astype(np.float64)
            
            # Scale and predict
            X_scaled = scaler.transform(X)
            predictions = model.predict(X_scaled)
            
            return [float(pred) for pred in predictions]
        
        except Exception as e:
            raise ValueError(f"Error making batch predictions: {str(e)}")
    
    def evaluate_model_on_dataset(
        self,
        model_id: int,
        df: pd.DataFrame,
        target_column: str,
        feature_columns: List[str]
    ) -> Dict[str, Any]:
        """
        Evaluate model performance on a dataset.
        
        Args:
            model_id: ID of trained model
            df: DataFrame with features and target
            target_column: Name of target column
            feature_columns: List of feature column names
            
        Returns:
            Dictionary with evaluation metrics
        """
        try:
            # Prepare data
            X, y, _ = self.prepare_data(df, target_column, feature_columns)
            
            # Make predictions
            predictions = self.batch_predict(model_id, df[feature_columns], feature_columns)
            
            # Calculate metrics
            r2 = r2_score(y, predictions)
            rmse = np.sqrt(mean_squared_error(y, predictions))
            mae = mean_absolute_error(y, predictions)
            
            return {
                "r2_score": float(r2),
                "rmse": float(rmse),
                "mae": float(mae),
                "num_samples": len(y),
                "predictions": predictions[:10]  # Return first 10 predictions as sample
            }
        
        except Exception as e:
            raise ValueError(f"Error evaluating model: {str(e)}")
