from flask import Blueprint, jsonify, redirect, request
from flask_login import current_user, login_required

from ai_agent.agent.agent import run_agent


ai_agent_bp = Blueprint("ai_agent", __name__, url_prefix="/ai-agent")


@ai_agent_bp.route("/", methods=["GET"])
@login_required
def chatbot():
    return redirect("/")


@ai_agent_bp.route("/chat", methods=["POST"])
@login_required
def chat():
    payload = request.get_json(silent=True) or {}
    message = (payload.get("message") or request.form.get("message") or "").strip()
    if not message:
        return jsonify({"error": "Message is required."}), 400

    result = run_agent(
        message,
        role=getattr(current_user, "department", "") or getattr(current_user, "role", ""),
        employee_id=getattr(current_user, "employee_id", ""),
    )

    return jsonify(result)


@ai_agent_bp.route("/health")
@login_required
def health():
    return jsonify({"status": "ok"})
