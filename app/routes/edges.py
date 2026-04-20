from flask import Blueprint, request, jsonify
from app.initialise import db
from app.models import Node, Edge
from app.services.graph_service import graph
from app.utils.errors import api_error
from app.utils.validators import require_fields

edges_bp = Blueprint("edges", __name__)


@edges_bp.route("/edges", methods=["POST"])
def add_edge():
    """Add a directed edge between two nodes.
    ---
    tags: [Edges]
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required: [source, destination, latency]
          properties:
            source: {type: string, example: ServerA}
            destination: {type: string, example: ServerB}
            latency: {type: number, example: 12.5}
    responses:
      201:
        description: Edge created
      400:
        description: Validation error
      404:
        description: Node not found
      409:
        description: Duplicate edge
    """
    data = request.get_json(silent=True)
    err = require_fields(data, "source", "destination", "latency")
    if err:
        return err

    src, dst, lat = data["source"].strip(), data["destination"].strip(), data["latency"]

    if not isinstance(lat, (int, float)) or lat <= 0:
        return api_error("INVALID_LATENCY", "Latency must be a positive number", 400)
    for name in (src, dst):
        if not graph.has_node(name):
            return api_error("NODE_NOT_FOUND", f"Node '{name}' not found", 404)
    if graph.has_edge(src, dst):
        return api_error("DUPLICATE_EDGE", f"Edge {src} → {dst} already exists", 409)

    edge = Edge(source=src, destination=dst, latency=float(lat))
    db.session.add(edge)
    db.session.commit()
    graph.add_edge(src, dst, float(lat))
    return jsonify(edge.to_dict()), 201


@edges_bp.route("/edges", methods=["GET"])
def list_edges():
    """List all edges.
    ---
    tags: [Edges]
    responses:
      200:
        description: Array of edges
    """
    return jsonify([e.to_dict() for e in Edge.query.all()])


@edges_bp.route("/edges/<int:edge_id>", methods=["DELETE"])
def delete_edge(edge_id):
    """Delete an edge.
    ---
    tags: [Edges]
    parameters:
      - in: path
        name: edge_id
        type: integer
        required: true
    responses:
      200:
        description: Edge deleted
      404:
        description: Edge not found
    """
    edge = db.session.get(Edge, edge_id)
    if not edge:
        return api_error("EDGE_NOT_FOUND", "Edge not found", 404)
    graph.remove_edge(edge.source, edge.destination)
    db.session.delete(edge)
    db.session.commit()
    return jsonify({"message": "Edge deleted"})
