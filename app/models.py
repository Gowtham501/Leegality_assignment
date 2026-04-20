"""All database models in a single module."""
import json
from datetime import datetime, timezone
from app.initialise import db


class Node(db.Model):
    __tablename__ = "nodes"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(128), unique=True, nullable=False, index=True)

    def to_dict(self):
        return {"id": self.id, "name": self.name}


class Edge(db.Model):
    __tablename__ = "edges"
    id = db.Column(db.Integer, primary_key=True)
    source = db.Column(db.String(128), db.ForeignKey("nodes.name"), nullable=False)
    destination = db.Column(db.String(128), db.ForeignKey("nodes.name"), nullable=False)
    latency = db.Column(db.Float, nullable=False)

    __table_args__ = (
        db.UniqueConstraint("source", "destination", name="uq_edge"),
    )

    def to_dict(self):
        return {"id": self.id, "source": self.source, "destination": self.destination, "latency": self.latency}


class RouteHistory(db.Model):
    __tablename__ = "route_history"
    id = db.Column(db.Integer, primary_key=True)
    source = db.Column(db.String(128), nullable=False, index=True)
    destination = db.Column(db.String(128), nullable=False, index=True)
    total_latency = db.Column(db.Float, nullable=False)
    path = db.Column(db.Text, nullable=False)
    queried_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), index=True)

    def to_dict(self):
        return {
            "id": self.id,
            "source": self.source,
            "destination": self.destination,
            "total_latency": self.total_latency,
            "path": json.loads(self.path),
            "queried_at": self.queried_at.isoformat(),
        }
