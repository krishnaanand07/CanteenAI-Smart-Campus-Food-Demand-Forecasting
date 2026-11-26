import json
from pathlib import Path
from fastapi import APIRouter
from app.core.config import settings
from app.schemas.dashboard import ModelMetricsResponse

router = APIRouter(prefix="/evaluation", tags=["Model Evaluation"])

PROJECT_ROOT = Path(__file__).resolve().parents[4]
EVALUATION_METRICS_PATH = (
    Path(settings.EVALUATION_METRICS_PATH)
    if settings.EVALUATION_METRICS_PATH
    else PROJECT_ROOT / "ml" / "artifacts" / "evaluation_metrics.json"
)


def load_evaluation_metrics_response(metrics_path: Path = EVALUATION_METRICS_PATH) -> ModelMetricsResponse:
    """
    Load real evaluation metrics produced by the ML training pipeline.
    Returns an explicit not-yet-evaluated state if evaluation artifacts do not exist.
    """
    if not metrics_path.exists():
        return ModelMetricsResponse(
            modelIdentifier=None,
            modelVersion=None,
            mae=None,
            rmse=None,
            mape=None,
            mapeValid=None,
            wape=None,
            evaluationDate=None,
            testDataDateRange=None,
            trainingDataDateRange=None,
            trainingSamplesCount=0,
            lastTrainedDate=None,
            isModelTrained=False,
            isSyntheticData=False,
            statusMessage=(
                "Model evaluation scores are not yet available. Execute the ML training pipeline "
                "(python -m ml.src.training.train) to generate authentic holdout test metrics."
            ),
        )

    with metrics_path.open("r", encoding="utf-8") as fh:
        data = json.load(fh)

    mape_valid = data.get("mape_valid")
    mape_val = data.get("mape") if mape_valid else None

    return ModelMetricsResponse(
        modelIdentifier=data.get("model_identifier"),
        modelVersion=data.get("model_version"),
        mae=data.get("mae"),
        rmse=data.get("rmse"),
        mape=mape_val,
        mapeValid=mape_valid,
        wape=data.get("wape"),
        evaluationDate=data.get("evaluation_date"),
        testDataDateRange=data.get("test_data_date_range"),
        trainingDataDateRange=data.get("training_data_date_range"),
        trainingSamplesCount=int(data.get("training_samples_count", 0)),
        lastTrainedDate=data.get("last_trained_date"),
        isModelTrained=bool(data.get("is_model_trained", True)),
        isSyntheticData=bool(data.get("is_synthetic_data", False)),
        statusMessage=data.get("status_message", "Evaluation metrics loaded."),
    )


@router.get("/metrics", response_model=ModelMetricsResponse)
def get_model_evaluation_metrics():
    """
    Retrieve real model evaluation metrics (MAE, RMSE, MAPE, model version, test range).
    Returns an explicit not-yet-evaluated state when artifacts are missing.
    """
    return load_evaluation_metrics_response(EVALUATION_METRICS_PATH)
