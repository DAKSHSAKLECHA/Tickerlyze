import os
from flask import Flask, jsonify, request
from flask_cors import CORS
from werkzeug.exceptions import HTTPException
from werkzeug.middleware.proxy_fix import ProxyFix
from config import Config
from services import database
from routes.stock_routes import stock_bp
from routes.ai_routes import ai_bp
from routes.earnings_routes import earnings_bp
from routes.watchlist_routes import watchlist_bp
from routes.dashboard_routes import dashboard_bp
from urllib.parse import parse_qs, urlparse

def create_app(test_config=None):
    app = Flask(__name__)
    app.config.update(MAX_CONTENT_LENGTH=8192, RATE_LIMIT_ENABLED=True,
        PRODUCTION=Config.APP_ENV != 'development')
    if test_config:
        app.config.update(test_config)
    if app.config['PRODUCTION'] and Config.DATABASE_URL:
        tls = parse_qs(urlparse(Config.DATABASE_URL).query).get('sslmode', [''])[0]
        if tls not in ('require', 'verify-ca', 'verify-full'):
            raise RuntimeError('Hosted PostgreSQL requires sslmode=require or stronger.')
    if '*' in Config.CORS_ORIGINS:
        raise RuntimeError('CORS_ORIGINS must contain explicit trusted origins.')
    if Config.TRUST_PROXY_COUNT:
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=Config.TRUST_PROXY_COUNT, x_proto=Config.TRUST_PROXY_COUNT)
    CORS(app, origins=Config.CORS_ORIGINS)
    database.init_database()
    database.import_legacy_data()
    for blueprint in (stock_bp, ai_bp, earnings_bp, watchlist_bp, dashboard_bp):
        app.register_blueprint(blueprint)

    @app.before_request
    def protect_api():
        if not request.path.startswith('/api/') or request.method == 'OPTIONS':
            return None
        origin = request.headers.get('Origin')
        if origin and origin not in Config.CORS_ORIGINS:
            return jsonify(error='This origin is not allowed.'), 403
        if app.config['RATE_LIMIT_ENABLED']:
            allowed, retry = database.consume('http:' + (request.remote_addr or 'unknown'), 180, 60)
            if not allowed:
                return jsonify(error='Too many requests. Please wait a moment.'), 429, {'Retry-After': str(retry)}

    @app.after_request
    def response_headers(response):
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['Permissions-Policy'] = 'camera=(), microphone=(), geolocation=()'
        if app.config['PRODUCTION']:
            response.headers['Strict-Transport-Security'] = 'max-age=31536000'
        if request.path.startswith('/api/'):
            response.headers['Content-Security-Policy'] = "default-src 'none'; frame-ancestors 'none'; base-uri 'none'"
            response.headers['Cache-Control'] = 'no-store'
        return response

    @app.get('/api/health')
    def health():
        return jsonify(status='ok')

    @app.errorhandler(HTTPException)
    def http_error(error):
        return jsonify(error=error.description), error.code

    @app.errorhandler(Exception)
    def unexpected(error):
        app.logger.exception('Request failed')
        return jsonify(error='The service is temporarily unavailable. Please retry shortly.'), 503

    return app

def __getattr__(name):
    # Keep existing Render start commands using app:app working during rollout.
    if name == 'app':
        application = create_app()
        globals()['app'] = application
        return application
    raise AttributeError(name)

if __name__ == '__main__':
    # Render requires a public bind address for its port scan and routing.
    host = '0.0.0.0' if os.getenv('RENDER') == 'true' else '127.0.0.1'
    create_app().run(host=host, port=Config.PORT, debug=False)
