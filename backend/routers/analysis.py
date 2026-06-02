from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
import json
from io import BytesIO

from database import get_db
from models import User, Dataset, AnalysisResult
from schemas import DataSummary, AnalysisResultResponse, DataCleaning
from auth import get_current_user_email
from services.file_service import DataLoadingService
from services.analysis_service import DataAnalysisService
from services.chart_service import ChartService
from services.report_service import ReportService

router = APIRouter(
    prefix="/analyze",
    tags=["Analysis"]
)

# Initialize services
data_service = DataLoadingService()
analysis_service = DataAnalysisService()
chart_service = ChartService()
report_service = ReportService()


async def verify_dataset_ownership(
    dataset_id: int,
    email: str = Depends(get_current_user_email),
    db: Session = Depends(get_db)
) -> Dataset:
    """
    Verify that the current user owns the dataset.
    
    Args:
        dataset_id: ID of dataset
        email: Current user's email
        db: Database session
        
    Returns:
        Dataset object if authorized
        
    Raises:
        HTTPException: If dataset not found or unauthorized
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


@router.get("/{dataset_id}/summary", response_model=dict)
async def get_data_summary(
    dataset: Dataset = Depends(verify_dataset_ownership),
    db: Session = Depends(get_db)
):
    """
    Get summary statistics for a dataset with charts and insights.
    Protected endpoint - only dataset owner can access.
    
    Args:
        dataset: Dataset object (verified ownership)
        db: Database session
        
    Returns:
        Summary statistics including rows, columns, data types, charts, and insights
    """
    try:
        # Load dataset
        df = data_service.load_data(dataset.file_path)
        
        # Get summary statistics
        summary = analysis_service.get_summary_statistics(df)
        summary["missing_values"] = analysis_service.detect_missing_values(df)
        summary["duplicates"] = analysis_service.detect_duplicates(df)
        
        # Generate automatic charts
        chart_paths = chart_service.generate_automatic_charts(df, dataset.id)
        
        # Generate chart descriptions
        chart_descriptions = {}
        for path in chart_paths:
            if 'bar' in path:
                chart_descriptions[path] = 'This bar chart visualizes categorical distributions and comparisons of record counts.'
            elif 'line' in path:
                chart_descriptions[path] = 'This line chart shows numeric trends and patterns over row index.'
            elif 'pie' in path:
                chart_descriptions[path] = 'This pie chart indicates the proportion of category contribution to numeric totals.'
            else:
                chart_descriptions[path] = 'This chart provides data visualization insights.'

        # Generate insights
        insights = chart_service.generate_insights(df)

        # Return structured response
        return {
            "summary": summary,
            "charts": chart_paths,
            "chart_descriptions": chart_descriptions,
            "insights": insights
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error analyzing dataset: {str(e)}"
        )


@router.get("/{dataset_id}/missing-values", response_model=dict)
async def detect_missing_values(
    dataset: Dataset = Depends(verify_dataset_ownership)
):
    """
    Detect and analyze missing values in dataset.
    
    Args:
        dataset: Dataset object (verified ownership)
        
    Returns:
        Missing value analysis with counts and percentages
    """
    try:
        df = data_service.load_data(dataset.file_path)
        missing_data = analysis_service.detect_missing_values(df)
        
        return missing_data
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error detecting missing values: {str(e)}"
        )


@router.get("/{dataset_id}/duplicates", response_model=dict)
async def detect_duplicates(
    dataset: Dataset = Depends(verify_dataset_ownership)
):
    """
    Detect duplicate rows in dataset.
    
    Args:
        dataset: Dataset object (verified ownership)
        
    Returns:
        Duplicate analysis with counts and sample duplicates
    """
    try:
        df = data_service.load_data(dataset.file_path)
        duplicates = analysis_service.detect_duplicates(df)
        
        return duplicates
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error detecting duplicates: {str(e)}"
        )


@router.post("/{dataset_id}/clean", response_model=dict)
async def clean_dataset(
    cleaning_config: DataCleaning,
    dataset: Dataset = Depends(verify_dataset_ownership),
    db: Session = Depends(get_db)
):
    """
    Clean dataset by handling missing values and/or removing duplicates.
    
    Args:
        cleaning_config: Configuration for data cleaning
        dataset: Dataset object (verified ownership)
        db: Database session
        
    Returns:
        Summary of cleaning operations performed
    """
    try:
        df = data_service.load_data(dataset.file_path)
        initial_rows = len(df)
        
        # Handle missing values
        if cleaning_config.handle_missing:
            df = analysis_service.handle_missing_values(df, method=cleaning_config.method)
        
        # Remove duplicates
        if cleaning_config.remove_duplicates:
            df = analysis_service.remove_duplicates(df)
        
        # Save cleaned dataset
        cleaned_filename = f"cleaned_{dataset.file_path}"
        if dataset.file_type == "csv":
            df.to_csv(cleaned_filename, index=False)
        else:
            df.to_excel(cleaned_filename, index=False)
        
        # Get cleaning summary
        summary = {
            "initial_rows": initial_rows,
            "final_rows": len(df),
            "rows_removed": initial_rows - len(df),
            "cleaning_applied": {
                "handle_missing": cleaning_config.handle_missing,
                "remove_duplicates": cleaning_config.remove_duplicates,
                "missing_value_method": cleaning_config.method if cleaning_config.handle_missing else None
            },
            "cleaned_file": cleaned_filename,
            "column_info": analysis_service.get_data_types_info(df)
        }
        
        return summary
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error cleaning dataset: {str(e)}"
        )


@router.get("/{dataset_id}/correlations", response_model=dict)
async def get_correlations(
    dataset: Dataset = Depends(verify_dataset_ownership),
    top_n: int = 10
):
    """
    Get correlation analysis for numeric columns.
    
    Args:
        dataset: Dataset object (verified ownership)
        top_n: Number of top correlations to return
        
    Returns:
        Correlation analysis with top correlations and correlation matrix
    """
    try:
        df = data_service.load_data(dataset.file_path)
        correlations = analysis_service.get_column_correlation(df, top_n=top_n)
        
        return correlations
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error calculating correlations: {str(e)}"
        )


@router.get("/{dataset_id}/data-types", response_model=dict)
async def get_data_types(
    dataset: Dataset = Depends(verify_dataset_ownership)
):
    """
    Get detailed data type information for all columns.
    
    Args:
        dataset: Dataset object (verified ownership)
        
    Returns:
        Data type analysis grouped by type with statistics
    """
    try:
        df = data_service.load_data(dataset.file_path)
        dtypes_info = analysis_service.get_data_types_info(df)
        
        return dtypes_info
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting data types: {str(e)}"
        )


@router.get("/{dataset_id}/value-counts/{column}", response_model=dict)
async def get_value_counts(
    column: str,
    dataset: Dataset = Depends(verify_dataset_ownership),
    top_n: int = 10
):
    """
    Get value counts for a specific column.
    
    Args:
        column: Column name to analyze
        dataset: Dataset object (verified ownership)
        top_n: Number of top values to return
        
    Returns:
        Value counts and statistics for the column
    """
    try:
        df = data_service.load_data(dataset.file_path)
        value_counts = analysis_service.get_value_counts(df, column, top_n=top_n)
        
        return value_counts
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting value counts: {str(e)}"
        )


@router.post("/{dataset_id}/export-summary", response_model=dict)
async def export_summary(
    dataset: Dataset = Depends(verify_dataset_ownership),
    db: Session = Depends(get_db)
):
    """
    Export complete data summary and store in database.
    
    Args:
        dataset: Dataset object (verified ownership)
        db: Database session
        
    Returns:
        Summary data that was exported
    """
    try:
        df = data_service.load_data(dataset.file_path)
        
        # Generate all analysis
        summary = analysis_service.get_summary_statistics(df)
        missing = analysis_service.detect_missing_values(df)
        duplicates = analysis_service.detect_duplicates(df)
        
        # Combine results
        complete_analysis = {
            "summary": summary,
            "missing_values": missing,
            "duplicates": duplicates
        }
        
        # Store in database
        analysis_record = AnalysisResult(
            dataset_id=dataset.id,
            analysis_type="complete_summary",
            result_data=json.dumps(complete_analysis)
        )
        
        db.add(analysis_record)
        db.commit()
        
        return {
            "message": "Summary exported successfully",
            "analysis_id": analysis_record.id,
            "dataset_id": dataset.id,
            "data": complete_analysis
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error exporting summary: {str(e)}"
        )


@router.get("/{dataset_id}/report")
async def generate_report(
    dataset: Dataset = Depends(verify_dataset_ownership),
    db: Session = Depends(get_db)
):
    """
    Generate a PDF report of the data analysis.
    
    Args:
        dataset: Dataset object (verified ownership)
        db: Database session
        
    Returns:
        PDF file as downloadable attachment
    """
    try:
        df = data_service.load_data(dataset.file_path)
        
        # Generate analysis summary
        summary = analysis_service.get_summary_statistics(df)
        
        # Generate insights
        data_types = summary.get('data_types', summary.get('dtypes', {}))
        insights = [
            f"Dataset contains {summary['total_rows']} rows and {summary['total_columns']} columns.",
            f"Memory usage: {summary.get('memory_usage_mb', 'N/A')} MB",
            f"Data types identified: {', '.join(sorted(set(data_types.values())))}",
        ]

        # Add missing values insight
        missing_stats = analysis_service.detect_missing_values(df)
        missing_by_column = missing_stats.get('missing_by_column', {})
        missing_cols = [col for col, count in missing_by_column.items() if count > 0]
        if missing_cols:
            insights.append(f"Missing values detected in {len(missing_cols)} columns: {', '.join(missing_cols)}")
        else:
            insights.append("No missing values detected in the dataset.")

        # Add duplicates insight
        duplicates = analysis_service.detect_duplicates(df)
        insights.append(f"Number of duplicate rows: {duplicates.get('total_duplicate_rows', 0)}")

        # Generate automatic charts for report
        chart_paths = chart_service.generate_automatic_charts(df, dataset.id)

        # Chart descriptions for report
        chart_descriptions = {}
        for path in chart_paths:
            if 'bar' in path:
                chart_descriptions[path] = 'This bar chart visualizes categorical distributions and comparisons of record counts.'
            elif 'line' in path:
                chart_descriptions[path] = 'This line chart shows numeric trends and patterns over row index.'
            elif 'pie' in path:
                chart_descriptions[path] = 'This pie chart indicates the proportion of category contribution to numeric totals.'
            else:
                chart_descriptions[path] = 'This chart provides data visualization insights.'

        # Generate report PDF
        pdf_content = report_service.generate_report(
            filename=f"report_{dataset.id}.pdf",
            dataset_name=getattr(dataset, 'file_name', dataset.file_path),
            summary=summary,
            insights=insights,
            chart_paths=chart_paths,
            chart_descriptions=chart_descriptions
        )
        
        # Return PDF as streaming response
        return StreamingResponse(
            iter([pdf_content]),
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename=data_analysis_report_{dataset.id}.pdf"}
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating report: {str(e)}"
        )
