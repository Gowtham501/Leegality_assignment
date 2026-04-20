"""Orchestrates shortest-path computation with async history persistence."""
import json
import atexit
import threading
from queue import Queue, Empty
from app.models import RouteHistory
from app.services.graph_service import graph

_history_queue = Queue()
_writer_thread = None
_stop_event = threading.Event()


def find_shortest(src: str, dst: str):
    result = graph.shortest_path(src, dst)
    if result is None:
        return None
    latency, path = result
    # Queue history write instead of blocking the response
    _history_queue.put({"source": src, "destination": dst, "total_latency": latency, "path": json.dumps(path)})
    return {"total_latency": round(latency, 4), "path": path}


def _history_writer(app):
    """Background thread: batches history writes every 0.5s or every 50 entries."""
    with app.app_context():
        from app.initialise import db
        while not _stop_event.is_set():
            batch = []
            try:
                # Block up to 0.5s for first item
                batch.append(_history_queue.get(timeout=0.5))
            except Empty:
                continue
            # Drain up to 49 more without blocking
            while len(batch) < 50:
                try:
                    batch.append(_history_queue.get_nowait())
                except Empty:
                    break
            db.session.bulk_insert_mappings(RouteHistory, batch)
            db.session.commit()
        # Flush remaining on shutdown
        remaining = []
        while not _history_queue.empty():
            try:
                remaining.append(_history_queue.get_nowait())
            except Empty:
                break
        if remaining:
            db.session.bulk_insert_mappings(RouteHistory, remaining)
            db.session.commit()


def start_history_writer(app):
    """Start the background writer thread. Call once at app init."""
    global _writer_thread
    if _writer_thread and _writer_thread.is_alive():
        return
    _stop_event.clear()
    _writer_thread = threading.Thread(target=_history_writer, args=(app,), daemon=True)
    _writer_thread.start()
    atexit.register(stop_history_writer)


def stop_history_writer():
    """Signal the writer to stop and flush remaining entries."""
    _stop_event.set()
    if _writer_thread:
        _writer_thread.join(timeout=5)
