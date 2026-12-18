
from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.sql import func

from database import base


class Task(base):
    __tablename__ = "tasks"

    task_id = Column(Integer, primary_key=True, index=True)
    task_name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)

    status = Column(
        String(20),
        default="incomplete",
        nullable=False
    )

    priority = Column(
        String(20),
        default="medium",
        nullable=False
    )

    category = Column(String(100), nullable=True)
    due_date = Column(DateTime, nullable=True)

    created_at = Column(
        DateTime,
        server_default=func.now(),
        nullable=False
    )

    updated_at = Column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
