from pydantic import BaseModel


class DashboardSummary(BaseModel):
    total_pos: int
    pos_with_plan: int
    pos_without_plan: int
    delayed_plans: int
    supplier_performance_placeholder: float
