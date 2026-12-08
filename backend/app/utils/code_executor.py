"""
DEPRECATED: бұл модуль `app/utils/executors/` пакетіне көшірілді
(subprocess/docker/judge0 деп үш backend-ке бөлінді).

Бұл файл тек ескі импорттар (`from app.utils.code_executor import
execute_task`) бұзылмас үшін қалдырылды — нақты логика енді
`app/utils/executors/__init__.py`-де.
"""
from app.utils.executors import CustomRunResult, RunReport, execute_custom, execute_task

__all__ = ["execute_task", "execute_custom", "RunReport", "CustomRunResult"]
