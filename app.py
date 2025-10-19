# app.py
from flask import Flask, render_template, request, jsonify
from calc_logic import evaluate, EvalError
from markupsafe import escape

app = Flask(__name__, static_folder="static", template_folder="templates")

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/evaluate", methods=["POST"])
def api_evaluate():
    data = request.get_json() or {}
    expr = data.get("expression", "")
    # small sanitize for logging only (we still use safe eval)
    try:
        result = evaluate(expr)
        # format to remove trailing .0 for integers
        if isinstance(result, float) and result.is_integer():
            result = int(result)
        return jsonify({"ok": True, "result": result, "expression": expr})
    except EvalError as e:
        return jsonify({"ok": False, "error": str(e)}), 400
    except Exception:
        return jsonify({"ok": False, "error": "Server error"}), 500

if __name__ == "__main__":
    app.run(debug=True)
