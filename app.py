from flask import Flask, render_template, request, jsonify
from werkzeug.exceptions import HTTPException
from main import send_message

app = Flask(__name__)
app.config["JSON_SORT_KEYS"] = False


@app.errorhandler(HTTPException)
def handle_http_exception(error):
    message = error.description or "Something went wrong."

    if request.path.startswith("/chat"):
        return jsonify({"error": message}), error.code or 500

    return render_template("index.html", page_title="Asami AVATA | Neural Interface", page_description="AI interface for intelligent conversations and automation."), error.code or 500


@app.errorhandler(Exception)
def handle_unexpected_error(error):
    app.logger.exception("Unhandled application error")

    if request.path.startswith("/chat"):
        return jsonify({"error": "The server encountered an unexpected error."}), 500

    return render_template("index.html", page_title="Asami AVATA | Neural Interface", page_description="AI interface for intelligent conversations and automation."), 500


@app.route("/")
def home():
    return render_template(
        "index.html",
        page_title="Asami AVATA | Neural Interface",
        page_description="AI-powered neural interface for conversations, automation, and intelligent assistance."
    )


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}

    message = data.get("message", "").strip()

    if not message:
        return jsonify({"error": "Message cannot be empty"}), 400

    try:
        response = send_message(message)
    except Exception:
        app.logger.exception("Webhook request failed")
        return jsonify({
            "response": "I’m temporarily unavailable. Please try again in a moment."
        }), 200

    if response is None:
        response = "I’m temporarily unavailable. Please try again in a moment."

    return jsonify({
        "response": str(response)
    })


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False,
        use_reloader=False
    )
