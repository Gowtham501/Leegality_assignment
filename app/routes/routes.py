from datetime import datetime
from flask import Blueprint, request, jsonify
from app.models import RouteHistory
from app.services.graph_service import graph
from app.services.route_service import find_shortest
from app.utils.errors import api_error
from app.utils.validators import require_fields

routes_bp = Blueprint("routes", __name__)


@routes_bp.route("/routes/shortest", methods=["POST"])
def shortest_route():
    """Compute shortest path between two nodes.
    ---
    tags: [Routes]
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required: [source, destination]
          properties:
            source: {type: string, example: ServerA}
            destination: {type: string, example: ServerD}
    responses:
      200:
        description: Shortest path found
        schema:
          type: object
          properties:
            total_latency: {type: number}
            path: {type: array, items: {type: string}}
      400:
        description: Validation error
      404:
        description: Node not found or no path exists
    """
    data = request.get_json(silent=True)
    err = require_fields(data, "source", "destination")
    if err:
        return err

    src, dst = data["source"].strip(), data["destination"].strip()
    for name in (src, dst):
        if not graph.has_node(name):
            return api_error("NODE_NOT_FOUND", f"Node '{name}' not found", 404)

    result = find_shortest(src, dst)
    if result is None:
        return api_error("NO_PATH", "No path exists", 404)
    return jsonify(result)


@routes_bp.route("/routes/history", methods=["GET"])
def route_history():
    """Get route query history with optional filters.
    ---
    tags: [Routes]
    parameters:
      - {in: query, name: source, type: string}
      - {in: query, name: destination, type: string}
      - {in: query, name: limit, type: integer, default: 50}
      - {in: query, name: date_from, type: string, format: date-time}
      - {in: query, name: date_to, type: string, format: date-time}
    responses:
      200:
        description: Array of route history entries
    """
    q = RouteHistory.query
    if src := request.args.get("source"):
        q = q.filter_by(source=src)
    if dst := request.args.get("destination"):
        q = q.filter_by(destination=dst)
    if df := request.args.get("date_from"):
        q = q.filter(RouteHistory.queried_at >= datetime.fromisoformat(df))
    if dt := request.args.get("date_to"):
        q = q.filter(RouteHistory.queried_at <= datetime.fromisoformat(dt))
    limit = request.args.get("limit", 50, type=int)
    return jsonify([r.to_dict() for r in q.order_by(RouteHistory.queried_at.desc()).limit(limit).all()])
