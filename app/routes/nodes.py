from flask import Blueprint, request, jsonify
from app.initialise import db
from app.models import Node, Edge
from app.services.graph_service import graph
from app.utils.errors import api_error
from app.utils.validators import require_fields

nodes_bp = Blueprint("nodes", __name__)


@nodes_bp.route("/nodes", methods=["POST"])
def add_node():
    """Add a new node.
    ---
    tags: [Nodes]
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required: [name]
          properties:
            name: {type: string, example: ServerA}
    responses:
      201:
        description: Node created
        schema:
          type: object
          properties:
            id: {type: integer}
            name: {type: string}
      400:
        description: Validation error
      409:
        description: Duplicate node
    """
    data = request.get_json(silent=True)
    err = require_fields(data, "name")
    if err:
        return err
    name = data["name"].strip()
    if graph.has_node(name):
        return api_error("DUPLICATE_NODE", f"Node '{name}' already exists", 409)
    node = Node(name=name)
    db.session.add(node)
    db.session.commit()
    graph.add_node(name)
    return jsonify(node.to_dict()), 201


@nodes_bp.route("/nodes", methods=["GET"])
def list_nodes():
    """List all nodes.
    ---
    tags: [Nodes]
    responses:
      200:
        description: Array of nodes
    """
    return jsonify([n.to_dict() for n in Node.query.all()])


@nodes_bp.route("/nodes/<int:node_id>", methods=["DELETE"])
def delete_node(node_id):
    """Delete a node and its connected edges.
    ---
    tags: [Nodes]
    parameters:
      - in: path
        name: node_id
        type: integer
        required: true
    responses:
      200:
        description: Node deleted
      404:
        description: Node not found
    """
    node = db.session.get(Node, node_id)
    if not node:
        return api_error("NODE_NOT_FOUND", "Node not found", 404)
    Edge.query.filter((Edge.source == node.name) | (Edge.destination == node.name)).delete()
    graph.remove_node(node.name)
    db.session.delete(node)
    db.session.commit()
    return jsonify({"message": f"Node '{node.name}' deleted"})
