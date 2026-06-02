from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd

from database import get_db
from models import User, Dataset, Visualization
from schemas import VisualizationResponse
from auth import get_current_user_email
from services.file_service import DataLoadingService
from services.visualization_service import VisualizationService

router = APIRouter(
    prefix="/visualize",
    tags=["Visualizations"]
)

# Initialize services
data_service = DataLoadingService()
viz_service = VisualizationService(output_dir="./visualizations")


def _is_numeric(df, column: str) -> bool:
    return column in df.columns and str(df[column].dtype).lower().startswith(("int", "float", "double"))


def _clean_value(value: Any) -> Any:
    if pd.isna(value):
        return None
    if hasattr(value, "item"):
        return value.item()
    return value


def _records(df, limit: int = 250) -> List[Dict[str, Any]]:
    clean_df = df.head(limit).copy()
    clean_df = clean_df.where(pd.notnull(clean_df), None)
    return [{str(key): _clean_value(value) for key, value in row.items()} for row in clean_df.to_dict(orient="records")]


def _category_aggregate(df, x_column: str, y_column: str, limit: int = 20) -> List[Dict[str, Any]]:
    chart_df = df[[x_column, y_column]].copy()
    chart_df[y_column] = pd.to_numeric(chart_df[y_column], errors="coerce")
    chart_df = chart_df.dropna(subset=[x_column, y_column])
    if chart_df.empty:
        raise ValueError("No usable category/value rows were found for this chart")
    grouped = chart_df.groupby(x_column, as_index=False)[y_column].sum()
    grouped = grouped.sort_values(y_column, ascending=False).head(limit)
    return _records(grouped, limit=limit)


def _histogram_data(df, column: str, bins: int = 16) -> List[Dict[str, Any]]:
    values = pd.to_numeric(df[column], errors="coerce").dropna()
    if values.empty:
        raise ValueError(f"Column '{column}' has no numeric values for a histogram")
    counts, edges = np.histogram(values, bins=min(bins, max(5, values.nunique())))
    return [
        {
            "range": f"{edges[index]:.2f} - {edges[index + 1]:.2f}",
            "count": int(count),
            "bin_start": float(edges[index]),
            "bin_end": float(edges[index + 1])
        }
        for index, count in enumerate(counts)
    ]


def _correlation_matrix(df) -> List[Dict[str, Any]]:
    numeric_df = df.select_dtypes(include=["number"])
    if numeric_df.shape[1] < 2:
        raise ValueError("Correlation heatmap requires at least two numeric columns")
    corr = numeric_df.corr(numeric_only=True).round(3).fillna(0)
    return [
        {
            "column": str(row_name),
            "values": [
                {"column": str(col_name), "value": float(corr.loc[row_name, col_name])}
                for col_name in corr.columns
            ]
        }
        for row_name in corr.index
    ]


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


@router.post("/{dataset_id}/bar", response_model=VisualizationResponse, status_code=status.HTTP_201_CREATED)
async def create_bar_chart(
    x_column: str = Query(...),
    y_column: str = Query(...),
    title: str = Query("Bar Chart"),
    dataset: Dataset = Depends(verify_dataset_ownership),
    db: Session = Depends(get_db)
):
    """
    Create a bar chart visualization.
    
    Args:
        x_column: Column name for X-axis
        y_column: Column name for Y-axis
        title: Chart title
        dataset: Dataset object (verified ownership)
        db: Database session
        
    Returns:
        Visualization metadata
    """
    try:
        df = data_service.load_data(dataset.file_path)
        
        # Validate columns
        if x_column not in df.columns:
            raise ValueError(f"X column '{x_column}' not found in dataset")
        if y_column not in df.columns:
            raise ValueError(f"Y column '{y_column}' not found in dataset")

        # Create chart
        chart_path = viz_service.create_bar_chart(df, x_column, y_column, title=title)
        
        # Store visualization metadata
        visualization = Visualization(
            dataset_id=dataset.id,
            chart_type="bar",
            chart_title=title,
            file_path=chart_path,
            x_column=x_column,
            y_column=y_column
        )
        
        db.add(visualization)
        db.commit()
        db.refresh(visualization)
        
        return visualization
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating bar chart: {str(e)}"
        )


@router.post("/{dataset_id}/line", response_model=VisualizationResponse, status_code=status.HTTP_201_CREATED)
async def create_line_chart(
    x_column: str = Query(...),
    y_columns: List[str] = Query(...),
    title: str = Query("Line Chart"),
    dataset: Dataset = Depends(verify_dataset_ownership),
    db: Session = Depends(get_db)
):
    """
    Create a line chart visualization.
    
    Args:
        x_column: Column name for X-axis
        y_columns: Column names for Y-axis (multiple lines)
        title: Chart title
        dataset: Dataset object (verified ownership)
        db: Database session
        
    Returns:
        Visualization metadata
    """
    try:
        df = data_service.load_data(dataset.file_path)
        
        # Validate columns
        if x_column not in df.columns:
            raise ValueError(f"X column '{x_column}' not found")
        
        for col in y_columns:
            if col not in df.columns:
                raise ValueError(f"Column '{col}' not found")
        
        # Create chart
        chart_path = viz_service.create_line_chart(df, x_column, y_columns, title=title)
        
        # Store visualization metadata
        visualization = Visualization(
            dataset_id=dataset.id,
            chart_type="line",
            chart_title=title,
            file_path=chart_path,
            x_column=x_column,
            y_column=",".join(y_columns)
        )
        
        db.add(visualization)
        db.commit()
        db.refresh(visualization)
        
        return visualization
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating line chart: {str(e)}"
        )


@router.post("/{dataset_id}/pie", response_model=VisualizationResponse, status_code=status.HTTP_201_CREATED)
async def create_pie_chart(
    x_column: str = Query(...),
    y_column: str = Query(...),
    title: str = Query("Pie Chart"),
    dataset: Dataset = Depends(verify_dataset_ownership),
    db: Session = Depends(get_db)
):
    """
    Create a pie chart visualization.
    
    Args:
        x_column: Column with category names
        y_column: Column with values
        title: Chart title
        dataset: Dataset object (verified ownership)
        db: Database session
        
    Returns:
        Visualization metadata
    """
    try:
        df = data_service.load_data(dataset.file_path)
        
        # Validate columns
        if x_column not in df.columns:
            raise ValueError(f"Category column '{x_column}' not found in dataset")
        if y_column not in df.columns:
            raise ValueError(f"Value column '{y_column}' not found in dataset")

        # Create chart - x_column is names, y_column is values
        chart_path = viz_service.create_pie_chart(df, y_column, x_column, title=title)
        
        # Store visualization metadata
        visualization = Visualization(
            dataset_id=dataset.id,
            chart_type="pie",
            chart_title=title,
            file_path=chart_path,
            x_column=x_column,
            y_column=y_column
        )
        
        db.add(visualization)
        db.commit()
        db.refresh(visualization)
        
        return visualization
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating pie chart: {str(e)}"
        )


@router.post("/{dataset_id}/histogram", response_model=VisualizationResponse, status_code=status.HTTP_201_CREATED)
async def create_histogram(
    column: str = Query(...),
    title: str = Query("Histogram"),
    nbins: int = Query(30, ge=5, le=100),
    dataset: Dataset = Depends(verify_dataset_ownership),
    db: Session = Depends(get_db)
):
    """
    Create a histogram visualization.
    
    Args:
        column: Column to visualize
        title: Chart title
        nbins: Number of bins
        dataset: Dataset object (verified ownership)
        db: Database session
        
    Returns:
        Visualization metadata
    """
    try:
        df = data_service.load_data(dataset.file_path)
        
        if column not in df.columns:
            raise ValueError(f"Column '{column}' not found")
        
        # Create chart
        chart_path = viz_service.create_histogram(df, column, title=title, nbins=nbins)
        
        # Store visualization metadata
        visualization = Visualization(
            dataset_id=dataset.id,
            chart_type="histogram",
            chart_title=title,
            file_path=chart_path,
            x_column=column
        )
        
        db.add(visualization)
        db.commit()
        db.refresh(visualization)
        
        return visualization
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating histogram: {str(e)}"
        )


@router.post("/{dataset_id}/scatter", response_model=VisualizationResponse, status_code=status.HTTP_201_CREATED)
async def create_scatter_plot(
    x_column: str = Query(...),
    y_column: str = Query(...),
    title: str = Query("Scatter Plot"),
    dataset: Dataset = Depends(verify_dataset_ownership),
    db: Session = Depends(get_db)
):
    """
    Create a scatter plot visualization.
    
    Args:
        x_column: Column name for X-axis
        y_column: Column name for Y-axis
        title: Chart title
        dataset: Dataset object (verified ownership)
        db: Database session
        
    Returns:
        Visualization metadata
    """
    try:
        df = data_service.load_data(dataset.file_path)
        
        if x_column not in df.columns or y_column not in df.columns:
            raise ValueError("Column not found in dataset")
        
        # Create chart
        chart_path = viz_service.create_scatter_chart(df, x_column, y_column, title=title)
        
        # Store visualization metadata
        visualization = Visualization(
            dataset_id=dataset.id,
            chart_type="scatter",
            chart_title=title,
            file_path=chart_path,
            x_column=x_column,
            y_column=y_column
        )
        
        db.add(visualization)
        db.commit()
        db.refresh(visualization)
        
        return visualization
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating scatter chart: {str(e)}"
        )


@router.post("/{dataset_id}/heatmap", response_model=VisualizationResponse, status_code=status.HTTP_201_CREATED)
async def create_correlation_heatmap(
    title: str = Query("Correlation Heatmap"),
    dataset: Dataset = Depends(verify_dataset_ownership),
    db: Session = Depends(get_db)
):
    """
    Create a correlation heatmap visualization.
    
    Args:
        title: Chart title
        dataset: Dataset object (verified ownership)
        db: Database session
        
    Returns:
        Visualization metadata
    """
    try:
        df = data_service.load_data(dataset.file_path)
        
        # Create chart
        chart_path = viz_service.create_heatmap(df, title=title)
        
        # Store visualization metadata
        visualization = Visualization(
            dataset_id=dataset.id,
            chart_type="heatmap",
            chart_title=title,
            file_path=chart_path
        )
        
        db.add(visualization)
        db.commit()
        db.refresh(visualization)
        
        return visualization
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating heatmap: {str(e)}"
        )


@router.post("/{dataset_id}/recharts", status_code=status.HTTP_201_CREATED)
async def create_recharts_data(
    chart_type: str = Query(...),
    x_column: Optional[str] = Query(None),
    y_column: Optional[str] = Query(None),
    y_columns: List[str] = Query(default=[]),
    title: str = Query("Chart"),
    dataset: Dataset = Depends(verify_dataset_ownership)
):
    """
    Return chart-ready JSON for the browser Recharts renderer.
    """
    try:
        df = data_service.load_data(dataset.file_path)
        chart_type = chart_type.lower()
        allowed_types = {
            "bar", "line", "area", "composed", "pie", "scatter", "histogram",
            "radar", "radial", "treemap", "heatmap"
        }
        if chart_type not in allowed_types:
            raise ValueError(f"Unsupported chart type '{chart_type}'")

        if chart_type == "heatmap":
            return {
                "chart_type": chart_type,
                "title": title,
                "matrix": _correlation_matrix(df),
                "data": [],
                "series": [],
                "description": "Shows correlation strength between numeric columns."
            }

        if chart_type == "histogram":
            if not x_column or x_column not in df.columns:
                raise ValueError("Histogram requires a valid numeric column")
            return {
                "chart_type": chart_type,
                "title": title,
                "x_column": "range",
                "y_column": "count",
                "source_column": x_column,
                "data": _histogram_data(df, x_column),
                "series": [{"key": "count", "name": "Count"}],
                "description": f"Shows how often values from '{x_column}' fall into each range."
            }

        if not x_column or x_column not in df.columns:
            raise ValueError("Please choose a valid X/category column")

        selected_y_columns = y_columns or ([y_column] if y_column else [])
        if not selected_y_columns:
            raise ValueError("Please choose at least one value column")
        for column in selected_y_columns:
            if column not in df.columns:
                raise ValueError(f"Column '{column}' not found")

        primary_y = selected_y_columns[0]

        if chart_type in {"bar", "pie", "radar", "radial", "treemap", "composed"}:
            if not _is_numeric(df, primary_y):
                raise ValueError(f"Value column '{primary_y}' must be numeric")
            limit = 10 if chart_type == "pie" else 20
            return {
                "chart_type": chart_type,
                "title": title,
                "x_column": x_column,
                "y_column": primary_y,
                "data": _category_aggregate(df, x_column, primary_y, limit=limit),
                "series": [{"key": primary_y, "name": primary_y}],
                "description": f"Aggregates '{primary_y}' by '{x_column}'."
            }

        if chart_type == "scatter":
            if not _is_numeric(df, x_column) or not _is_numeric(df, primary_y):
                raise ValueError("Scatter plots require numeric X and Y columns")
            plot_df = df[[x_column, primary_y]].copy()
            plot_df[x_column] = pd.to_numeric(plot_df[x_column], errors="coerce")
            plot_df[primary_y] = pd.to_numeric(plot_df[primary_y], errors="coerce")
            plot_df = plot_df.dropna(subset=[x_column, primary_y])
            if plot_df.empty:
                raise ValueError("No usable numeric rows were found for this scatter plot")
            return {
                "chart_type": chart_type,
                "title": title,
                "x_column": x_column,
                "y_column": primary_y,
                "data": _records(plot_df, limit=500),
                "series": [{"key": primary_y, "name": primary_y}],
                "description": f"Plots the relationship between '{x_column}' and '{primary_y}'."
            }

        for column in selected_y_columns:
            if not _is_numeric(df, column):
                raise ValueError(f"Series column '{column}' must be numeric")
        plot_columns = [x_column] + selected_y_columns
        plot_df = df[plot_columns].copy()
        for column in selected_y_columns:
            plot_df[column] = pd.to_numeric(plot_df[column], errors="coerce")
        plot_df = plot_df.dropna(subset=selected_y_columns, how="all")
        if plot_df.empty:
            raise ValueError("No usable numeric rows were found for this chart")

        return {
            "chart_type": chart_type,
            "title": title,
            "x_column": x_column,
            "y_column": ",".join(selected_y_columns),
            "data": _records(plot_df, limit=300),
            "series": [{"key": column, "name": column} for column in selected_y_columns],
            "description": f"Plots {', '.join(selected_y_columns)} across '{x_column}'."
        }

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating Recharts data: {str(e)}"
        )


@router.get("/{dataset_id}/charts", response_model=List[VisualizationResponse])
async def list_visualizations(
    dataset: Dataset = Depends(verify_dataset_ownership),
    db: Session = Depends(get_db)
):
    """
    List all visualizations for a dataset.
    
    Args:
        dataset: Dataset object (verified ownership)
        db: Database session
        
    Returns:
        List of visualizations
    """
    try:
        visualizations = db.query(Visualization).filter(
            Visualization.dataset_id == dataset.id
        ).all()
        
        return visualizations
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )
