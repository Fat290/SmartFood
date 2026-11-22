"""Imports every context's models so Base.metadata knows all tables (Alembic autogenerate, tests)."""

from app.core.db import Base
from app.modules.advisory.infrastructure import models as advisory
from app.modules.identity.infrastructure import models as identity
from app.modules.inventory.infrastructure import models as inventory
from app.modules.notification.infrastructure import models as notification
from app.modules.recognition.infrastructure import models as recognition

__all__ = ["Base", "advisory", "identity", "inventory", "notification", "recognition"]
