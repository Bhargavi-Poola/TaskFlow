from datetime import datetime, timezone
from app import db


class Task(db.Model):
    __tablename__ = "tasks"

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)

    status = db.Column(db.String(30), default="Pending")
    priority = db.Column(db.String(20), default="Medium")

    due_date = db.Column(db.Date)
    
    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    created_by = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    assigned_to = db.Column(
        db.Integer,
        db.ForeignKey("users.id")
    )

    assigned_user = db.relationship(
        "User",
        back_populates="tasks",
        foreign_keys=[assigned_to]
    )