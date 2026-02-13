from flask import Flask, send_from_directory, jsonify
from flask_cors import CORS
from flask_mail import Mail
from flask_login import LoginManager
from models import db, User
from auth import auth_bp
from config import Config
import os

# Initialize extensions
mail = Mail()
login_manager = LoginManager()

def create_app(config_class=Config):
    app = Flask(__name__, static_folder='static')
    app.config.from_object(config_class)
    
    # Initialize extensions with app
    db.init_app(app)
    mail.init_app(app)
    login_manager.init_app(app)
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    
    # Register blueprints
    app.register_blueprint(auth_bp)
    
    # Create database tables
    with app.app_context():
        db.create_all()
        
        # Create database directory if it doesn't exist
        if not os.path.exists('database'):
            os.makedirs('database')
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    # Serve static files
    @app.route('/')
    def serve_frontend():
        return send_from_directory('static', 'index.html')
    
    @app.route('/<path:path>')
    def serve_static(path):
        return send_from_directory('static', path)
    
    # API health check
    @app.route('/api/health')
    def health_check():
        return jsonify({'status': 'healthy', 'service': 'SwiftSort.AI Backend'}), 200
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Resource not found'}), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return jsonify({'error': 'Internal server error'}), 500
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=app.config['DEBUG'], host='0.0.0.0', port=5000)