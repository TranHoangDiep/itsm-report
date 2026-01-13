"""
Flask Application Factory
"""
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_marshmallow import Marshmallow
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from flask_restx import Api
import logging
from logging.handlers import RotatingFileHandler
import os

# Initialize extensions
db = SQLAlchemy()
ma = Marshmallow()
jwt = JWTManager()

def create_app(config_name='development'):
    """Create and configure Flask application"""
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(f'app.config.{config_name.capitalize()}Config')
    
    # Initialize extensions
    db.init_app(app)
    ma.init_app(app)
    jwt.init_app(app)
    CORS(app)
    
    # Initialize Flask-RESTX API
    api = Api(
        app,
        version='1.0',
        title='ITSM Ticket Reporting API',
        description='Integration layer for ITSM ticket processing and reporting',
        doc='/api/docs'
    )
    
    # Register API blueprints
    from app.routes import tickets, reports, customers, manageengine, customer_detail, workload, customer_reports
    api.add_namespace(tickets.api, path='/api/tickets')
    api.add_namespace(reports.api, path='/api/report')
    api.add_namespace(customers.api, path='/api/customers')
    api.add_namespace(manageengine.api, path='/api/manageengine')
    api.add_namespace(customer_detail.api, path='/api/customer-detail')
    api.add_namespace(workload.api, path='/api/workload')
    api.add_namespace(customer_reports.api, path='/api/customer-reports')
    
    # Register dashboard blueprint (web UI)
    from app.routes.dashboard import dashboard_bp
    app.register_blueprint(dashboard_bp)
    
    # Register error handlers
    from app.middleware.error_handler import register_error_handlers
    register_error_handlers(app)
    
    # Setup logging
    setup_logging(app)
    
    # Create database tables
    with app.app_context():
        db.create_all()
    
    return app

def setup_logging(app):
    """Configure application logging"""
    if not app.debug:
        if not os.path.exists('logs'):
            os.mkdir('logs')
        
        file_handler = RotatingFileHandler(
            app.config.get('LOG_FILE', 'logs/itsm-reporting.log'),
            maxBytes=10240000,
            backupCount=10
        )
        file_handler.setFormatter(logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
        ))
        file_handler.setLevel(logging.INFO)
        app.logger.addHandler(file_handler)
        
        app.logger.setLevel(logging.INFO)
        app.logger.info('ITSM Reporting Service startup')
