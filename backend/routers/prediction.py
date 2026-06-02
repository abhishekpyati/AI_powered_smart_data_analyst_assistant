from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime

from database import get_db
from models import User, Dataset, PredictionModel
from schemas import PredictionRequest, PredictionResponse, PredictionData
from auth import get_current_user_email
from services.file_service import DataLoadingService
from services.prediction_service import PredictionService

router = APIRouter(
    prefix="/predict",
    tags=["Predictions"]
)

# Initialize services
data_service = DataLoadingService()
prediction_service = PredictionService(model_dir="./trained_models")


async def verify_dataset_ownership(
    dataset_id: int,
    email: str = Depends(get_current_user_email),
    db: Session = Depends(get_db)
) -> Dataset:
    """
    Verify that the current user owns the dataset.
    """
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    dataset = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not dataset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dataset not found"
        )
    
    if dataset.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to access this dataset"
        )
    
    return dataset


@router.post("/train", status_code=status.HTTP_201_CREATED)
async def train_model(
    request: PredictionRequest,
    dataset: Dataset = Depends(verify_dataset_ownership),
    db: Session = Depends(get_db)
):
    """
    Train a prediction model on dataset.
    Currently supports Linear Regression.
    
    Args:
        request: Prediction request with dataset_id, target, features, and model_type
        dataset: Dataset object (verified ownership)
        db: Database session
        
    Returns:
        Model information with training metrics
    """
    try:
        # Load dataset
        df = data_service.load_data(dataset.file_path)
        
        # Train model based on type
        if request.model_type == "linear_regression":
            model_data = prediction_service.train_linear_regression(
                df,
                request.target_column,
                request.feature_columns
            )
        else:
            raise ValueError(f"Model type '{request.model_type}' not supported")
        
        # Save model to database
        trained_model = PredictionModel(
            dataset_id=dataset.id,
            model_type=request.model_type,
            target_column=request.target_column,
            r_squared=model_data["metrics"]["r2_test"],
            trained_at=datetime.utcnow()
        )
        
        db.add(trained_model)
        db.commit()
        db.refresh(trained_model)
        
        # Save model files
        model_path = prediction_service.save_model(model_data, trained_model.id)
        trained_model.model_path = model_path
        db.commit()
        
        return {
            "model_id": trained_model.id,
            "dataset_id": dataset.id,
            "model_type": request.model_type,
            "target_column": request.target_column,
            "feature_columns": request.feature_columns,
            "metrics": model_data["metrics"],
            "feature_importance": model_data["feature_importance"],
            "intercept": model_data["intercept"],
            "training_samples": model_data["training_samples"],
            "test_samples": model_data["test_samples"],
            "trained_at": trained_model.trained_at
        }
        
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error training model: {str(e)}"
        )


@router.get("/list/{dataset_id}", response_model=list)
async def list_models(
    dataset: Dataset = Depends(verify_dataset_ownership),
    db: Session = Depends(get_db)
):
    """
    List all trained models for a dataset.
    
    Args:
        dataset: Dataset object (verified ownership)
        db: Database session
        
    Returns:
        List of trained models
    """
    try:
        models = db.query(PredictionModel).filter(
            PredictionModel.dataset_id == dataset.id
        ).all()
        
        return [
            {
                "model_id": m.id,
                "model_type": m.model_type,
                "target_column": m.target_column,
                "r_squared": m.r_squared,
                "trained_at": m.trained_at
            }
            for m in models
        ]
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.post("/single")
async def make_prediction(
    request: PredictionData,
    db: Session = Depends(get_db),
    email: str = Depends(get_current_user_email)
):
    """
    Make a single prediction using trained model.
    
    Args:
        request: Prediction data with model_id and features
        db: Database session
        email: Current user's email
        
    Returns:
        Predicted value
    """
    try:
        # Get model and verify ownership
        model = db.query(PredictionModel).filter(
            PredictionModel.id == request.model_id
        ).first()
        
        if not model:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Model not found"
            )
        
        # Verify dataset ownership
        dataset = db.query(Dataset).filter(Dataset.id == model.dataset_id).first()
        user = db.query(User).filter(User.email == email).first()
        
        if dataset.user_id != user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have permission to use this model"
            )
        
        # Get model metadata to retrieve feature names
        # This is a simplified version - in production, you'd store feature names in DB
        dataset_obj = dataset
        
        # Make prediction
        # Note: This is a simplified example. Feature order matters!
        feature_names = list(request.features.keys())
        prediction = prediction_service.make_prediction(
            request.model_id,
            request.features,
            feature_names
        )
        
        return {
            "model_id": request.model_id,
            "features": request.features,
            "prediction": prediction
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error making prediction: {str(e)}"
        )


@router.post("/batch/{dataset_id}")
async def batch_predict(
    dataset: Dataset = Depends(verify_dataset_ownership),
    model_id: int = None,
    db: Session = Depends(get_db)
):
    """
    Make batch predictions on entire dataset.
    
    Args:
        dataset: Dataset object (verified ownership)
        model_id: ID of trained model
        db: Database session
        
    Returns:
        List of predictions for all rows
    """
    try:
        if model_id is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="model_id parameter required"
            )
        
        # Get model
        model = db.query(PredictionModel).filter(
            PredictionModel.id == model_id,
            PredictionModel.dataset_id == dataset.id
        ).first()
        
        if not model:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Model not found for this dataset"
            )
        
        # Load dataset and make predictions
        df = data_service.load_data(dataset.file_path)
        
        # Get feature columns (would need to be stored in DB in production)
        # For now, use all columns except target
        feature_columns = [col for col in df.columns if col != model.target_column]
        
        predictions = prediction_service.batch_predict(
            model_id,
            df,
            feature_columns
        )
        
        return {
            "model_id": model_id,
            "dataset_id": dataset.id,
            "predictions": predictions,
            "num_predictions": len(predictions)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error making batch predictions: {str(e)}"
        )


@router.post("/evaluate/{dataset_id}")
async def evaluate_model(
    dataset: Dataset = Depends(verify_dataset_ownership),
    model_id: int = None,
    target_column: str = None,
    db: Session = Depends(get_db)
):
    """
    Evaluate model performance on dataset.
    
    Args:
        dataset: Dataset object (verified ownership)
        model_id: ID of trained model
        target_column: Name of target column
        db: Database session
        
    Returns:
        Model evaluation metrics
    """
    try:
        if model_id is None or target_column is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="model_id and target_column parameters required"
            )
        
        # Get model
        model = db.query(PredictionModel).filter(
            PredictionModel.id == model_id,
            PredictionModel.dataset_id == dataset.id
        ).first()
        
        if not model:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Model not found for this dataset"
            )
        
        # Load dataset
        df = data_service.load_data(dataset.file_path)
        
        # Get feature columns
        feature_columns = [col for col in df.columns if col != target_column]
        
        # Evaluate model
        metrics = prediction_service.evaluate_model_on_dataset(
            model_id,
            df,
            target_column,
            feature_columns
        )
        
        return {
            "model_id": model_id,
            "dataset_id": dataset.id,
            "metrics": metrics
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error evaluating model: {str(e)}"
        )


@router.delete("/{model_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_model(
    model_id: int,
    email: str = Depends(get_current_user_email),
    db: Session = Depends(get_db)
):
    """
    Delete a trained model.
    
    Args:
        model_id: ID of model to delete
        email: Current user's email
        db: Database session
    """
    try:
        # Get model
        model = db.query(PredictionModel).filter(PredictionModel.id == model_id).first()
        
        if not model:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Model not found"
            )
        
        # Verify ownership through dataset
        dataset = db.query(Dataset).filter(Dataset.id == model.dataset_id).first()
        user = db.query(User).filter(User.email == email).first()
        
        if dataset.user_id != user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have permission to delete this model"
            )
        
        # Delete from database
        db.delete(model)
        db.commit()
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error deleting model: {str(e)}"
        )
