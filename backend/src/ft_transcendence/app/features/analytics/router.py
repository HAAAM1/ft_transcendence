from fastapi import APIRouter

from ft_transcendence.app.core.dependencies import CurrentAccountDep, SessionDep
from ft_transcendence.app.features.analytics.schemas import AnalyticsResponse
from ft_transcendence.app.features.analytics.service import get_analytics

analytics_router = APIRouter(prefix="/analytics", tags=["analytics"])


@analytics_router.get("/me", response_model=AnalyticsResponse)
def read_my_analytics(
    current_account: CurrentAccountDep,
    db: SessionDep,
) -> AnalyticsResponse:
    return get_analytics(db, current_account.id)
