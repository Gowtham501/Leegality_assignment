# Network Route Optimization Service

A Flask-based backend service that models a network of nodes and directed edges, and computes the **shortest path (minimum latency)** between nodes using Dijkstra's algorithm.

---

## Quick Start

```bash
# 1. Create virtual environment
python -m venv venv && source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the server
python app.py
```

The server starts at `http://localhost:5000`.

---

## API Documentation (Swagger)

Interactive docs available at:

```
http://localhost:5000/docs
```

---

## API Endpoints

### Nodes

| Method | Endpoint        | Description         |
|--------|-----------------|---------------------|
| POST   | `/nodes`        | Add a node          |
| GET    | `/nodes`        | List all nodes      |
| DELETE | `/nodes/{id}`   | Delete a node       |

### Edges

| Method | Endpoint        | Description         |
|--------|-----------------|---------------------|
| POST   | `/edges`        | Add a directed edge |
| GET    | `/edges`        | List all edges      |
| DELETE | `/edges/{id}`   | Delete an edge      |

### Routes

| Method | Endpoint            | Description                |
|--------|---------------------|----------------------------|
| POST   | `/routes/shortest`  | Compute shortest path      |
| GET    | `/routes/history`   | Query route computation history |

---

## Example Requests

### Add nodes and an edge

```bash
curl -X POST http://localhost:5000/nodes -H "Content-Type: application/json" -d '{"name":"ServerA"}'
curl -X POST http://localhost:5000/nodes -H "Content-Type: application/json" -d '{"name":"ServerB"}'
curl -X POST http://localhost:5000/edges -H "Content-Type: application/json" \
  -d '{"source":"ServerA","destination":"ServerB","latency":12.5}'
```

### Find shortest path

```bash
curl -X POST http://localhost:5000/routes/shortest -H "Content-Type: application/json" \
  -d '{"source":"ServerA","destination":"ServerB"}'
```

### View route history

```bash
curl "http://localhost:5000/routes/history?source=ServerA&limit=10"
```

---

## Design Decisions

### Why Dijkstra's Algorithm
All edge weights (latencies) are positive, making Dijkstra optimal — O((V+E) log V) with a binary heap. No need for Bellman-Ford's negative-weight support.

### Why Adjacency List
An adjacency list (`defaultdict(dict)`) provides O(1) neighbor lookup and O(degree) iteration. For sparse graphs (typical in network topologies), this is far more memory-efficient than an adjacency matrix.

### Why In-Memory + DB Hybrid
- **In-memory graph** for O((V+E) log V) pathfinding without DB round-trips.
- **SQLite/Postgres persistence** ensures data survives restarts.
- The graph is rebuilt from the DB on startup — best of both worlds.

---

## Assumptions

- **Directed graph** — edge A→B does not imply B→A.
- **Positive latency** — enforced at the API layer.
- **No duplicate edges** — unique constraint on (source, destination).
- **Scale** — designed for ~10k nodes, ~100k edges.
- **SQLite by default** — switch to Postgres via `DATABASE_URL` env var.

---

## Testing

```bash
pytest tests/ -v
```

---

## Project Structure

```
app/
├── routes/
│   ├── nodes.py          # Node CRUD endpoints
│   ├── edges.py          # Edge CRUD endpoints
│   └── routes.py         # Shortest path & history
├── services/
│   ├── graph_service.py  # In-memory graph + Dijkstra
│   └── route_service.py  # Orchestration layer
├── models/
│   ├── node.py           # Node ORM model
│   ├── edge.py           # Edge ORM model
│   └── history.py        # Route history ORM model
├── utils/
│   ├── validators.py     # Input validation helpers
│   └── errors.py         # Standardised error responses
└── __init__.py           # App factory

app.py                    # Entry point
config.py                 # Configuration
tests/test_app.py         # Test suite
```

---

## Environment Variables

| Variable       | Default                  | Description             |
|----------------|--------------------------|-------------------------|
| `DATABASE_URL` | `sqlite:///network.db`   | Database connection URI |
