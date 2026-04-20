from flask import Flask
from flasgger import Swagger
from app.initialise import get_db_connection, get_logger, create_tables
from app.routes.nodes import nodes_bp
from app.routes.edges import edges_bp
from app.routes.routes import routes_bp

SWAGGER_TPL = {
    "info": {
        "title": "Network Route Optimization Service",
        "description": "Compute shortest-path (minimum latency) across a directed network graph.",
        "version": "1.0.0",
    },
    "basePath": "/",
}

SWAGGER_CFG = {
    "headers": [],
    "specs": [
        {
            "endpoint": "apispec",
            "route": "/apispec.json",
            "rule_filter": lambda rule: True,
            "model_filter": lambda tag: True,
        }
    ],
    "static_url_path": "/flasgger_static",
    "swagger_ui": True,
    "specs_route": "/docs",
}


def create_app(cfg=None):
    app = Flask(__name__)

    # If a config override is provided (e.g. tests), apply it before DB init
    if cfg:
        app.config.from_object(cfg)

    # DB connection from .env via initialise helpers (skips URI if already set by cfg)
    db = get_db_connection(app)

    # Logger
    logger = get_logger()
    app.logger.handlers = logger.handlers
    app.logger.setLevel(logger.level)

    Swagger(app, template=SWAGGER_TPL, config=SWAGGER_CFG)

    app.register_blueprint(nodes_bp)
    app.register_blueprint(edges_bp)
    app.register_blueprint(routes_bp)

    # Create tables & bootstrap graph
    create_tables(app)
    with app.app_context():
        from app.services.graph_service import graph
        graph.load_from_db()
        logger.info("Application initialised — graph loaded from DB")

    return app
