"""statscli: консольный калькулятор статистических показателей."""

from .analyzers import compute_statistics
from .analyzers.dataset import Dataset
from .exceptions import DataFormatError, EmptyDataError, StatsError
from .factories import (
    create_normalizer,
    create_outlier_filter,
    create_pipeline,
    create_range_filter,
)
from .pipeline import DataPipeline

__version__ = "1.0.0"

__all__ = [
    "DataFormatError",
    "DataPipeline",
    "Dataset",
    "EmptyDataError",
    "StatsError",
    "compute_statistics",
    "create_normalizer",
    "create_outlier_filter",
    "create_pipeline",
    "create_range_filter",
]
