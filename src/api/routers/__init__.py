from . import activities, analytics, auth, contacts, deals, organizations, tasks
from .activities import router as activities_router
from .analytics import router as analytics_router

# Импортируем все роутеры
from .auth import router as auth_router
from .contacts import router as contacts_router
from .deals import router as deals_router
from .organizations import router as organizations_router
from .tasks import router as tasks_router
