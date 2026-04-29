from flask import Flask, jsonify
from pymongo.errors import PyMongoError

from database.config import DB_NAME, get_database


def create_app() -> Flask:
    app = Flask(__name__)

    @app.get("/api/health")
    def healthcheck():
        mongo_status = "connected"

        try:
            get_database().command("ping")
        except PyMongoError as error:
            mongo_status = "unavailable"
            return (
                jsonify(
                    {
                        "status": "degraded",
                        "database": {
                            "name": DB_NAME,
                            "status": mongo_status,
                            "error": str(error),
                        },
                    }
                ),
                503,
            )

        return jsonify(
            {
                "status": "ok",
                "database": {
                    "name": DB_NAME,
                    "status": mongo_status,
                },
            }
        )

    @app.errorhandler(404)
    def not_found(_error):
        return jsonify({"error": "Resource not found."}), 404

    @app.errorhandler(500)
    def internal_error(_error):
        return jsonify({"error": "Internal server error."}), 500

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
