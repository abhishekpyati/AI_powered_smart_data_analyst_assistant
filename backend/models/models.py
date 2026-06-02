from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Float, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()


class User(Base):
    """
    User model for storing user information.
    """
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationship with datasets
    datasets = relationship("Dataset", back_populates="owner", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<User(id={self.id}, name={self.name}, email={self.email})>"


class Dataset(Base):
    """
    Dataset model for storing information about uploaded data files.
    """
    __tablename__ = "datasets"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    file_name = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)
    rows = Column(Integer, nullable=True)  # Number of rows in dataset
    columns = Column(Integer, nullable=True)  # Number of columns in dataset
    upload_date = Column(DateTime, default=datetime.utcnow, index=True)
    file_type = Column(String(50), nullable=False)  # csv, xlsx, xls
    file_size = Column(Integer, nullable=True)  # File size in bytes
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationship with user
    owner = relationship("User", back_populates="datasets")
    # Relationship with analysis results
    analysis_results = relationship("AnalysisResult", back_populates="dataset", cascade="all, delete-orphan")
    # Relationship with visualizations
    visualizations = relationship("Visualization", back_populates="dataset", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Dataset(id={self.id}, file_name={self.file_name}, user_id={self.user_id})>"


class AnalysisResult(Base):
    """
    Model to store analysis results for datasets.
    """
    __tablename__ = "analysis_results"

    id = Column(Integer, primary_key=True, index=True)
    dataset_id = Column(Integer, ForeignKey("datasets.id"), nullable=False, index=True)
    analysis_type = Column(String(100), nullable=False)  # missing_values, duplicates, summary, etc.
    result_data = Column(Text, nullable=False)  # JSON string of analysis results
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationship with dataset
    dataset = relationship("Dataset", back_populates="analysis_results")

    def __repr__(self):
        return f"<AnalysisResult(id={self.id}, dataset_id={self.dataset_id}, type={self.analysis_type})>"


class Visualization(Base):
    """
    Model to store information about generated visualizations.
    """
    __tablename__ = "visualizations"

    id = Column(Integer, primary_key=True, index=True)
    dataset_id = Column(Integer, ForeignKey("datasets.id"), nullable=False, index=True)
    chart_type = Column(String(50), nullable=False)  # bar, line, pie, scatter, etc.
    chart_title = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    x_column = Column(String(255), nullable=True)
    y_column = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationship with dataset
    dataset = relationship("Dataset", back_populates="visualizations")

    def __repr__(self):
        return f"<Visualization(id={self.id}, chart_type={self.chart_type})>"


class PredictionModel(Base):
    """
    Model to store prediction results and trained models.
    """
    __tablename__ = "prediction_models"

    id = Column(Integer, primary_key=True, index=True)
    dataset_id = Column(Integer, ForeignKey("datasets.id"), nullable=False, index=True)
    model_type = Column(String(100), nullable=False)  # linear_regression, etc.
    target_column = Column(String(255), nullable=False)
    r_squared = Column(Float, nullable=True)  # Model accuracy
    model_path = Column(String(500), nullable=True)  # Path to saved model
    created_at = Column(DateTime, default=datetime.utcnow)
    trained_at = Column(DateTime, nullable=True)

    def __repr__(self):
        return f"<PredictionModel(id={self.id}, model_type={self.model_type})>"
