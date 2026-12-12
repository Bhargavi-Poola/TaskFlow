from datetime import date
from flask import Blueprint, request, jsonify, g
from app import db
from app.models import Task, User
from app.middleware.auth import token_required

tasks_bp = Blueprint("tasks", __name__, url_prefix="/api/tasks")


def task_to_dict(task):
    return {
        "id": task.id,
        "title": task.title,
        "description": task.description,
        "status": task.status,
        "priority": task.priority,
        "due_date": task.due_date.isoformat() if task.due_date else None,
        "created_by": task.created_by,
        "assigned_to": task.assigned_to,
        "created_at": task.created_at.isoformat() if task.created_at else None
    }


# CREATE TASK
@tasks_bp.route("/", methods=["POST"])
@token_required
def create_task():
    data = request.get_json(silent=True) or {}

    title = data.get("title")
    description = data.get("description", "")
    priority = data.get("priority", "Medium")
    status = data.get("status", "Pending")
    assigned_to = data.get("assigned_to")
    due_date = data.get("due_date")

    if not isinstance(title, str) or not title.strip():
        return jsonify({"error": "Task title is required"}), 400

    if not isinstance(description, str):
        return jsonify({"error": "Description must be text"}), 400

    if priority not in ["Low", "Medium", "High"]:
        return jsonify({"error": "Invalid priority"}), 400

    if status not in ["Pending", "In Progress", "Completed"]:
        return jsonify({"error": "Invalid status"}), 400

    if assigned_to is not None:
        if not isinstance(assigned_to, int) or isinstance(assigned_to, bool):
            return jsonify({"error": "Invalid assigned user ID"}), 400

        if not db.session.get(User, assigned_to):
            return jsonify({"error": "Assigned user not found"}), 404

    parsed_date = None

    if due_date:
        try:
            parsed_date = date.fromisoformat(due_date)
        except (ValueError, TypeError):
            return jsonify({"error": "Invalid due date. Use YYYY-MM-DD"}), 400

    task = Task(
        title=title.strip(),
        description=description.strip(),
        priority=priority,
        status=status,
        due_date=parsed_date,
        created_by=g.current_user.id,
        assigned_to=assigned_to
    )

    db.session.add(task)
    db.session.commit()

    return jsonify({
        "message": "Task created successfully",
        "task": task_to_dict(task)
    }), 201


# GET ALL TASKS
@tasks_bp.route("/", methods=["GET"])
@token_required
def get_tasks():
    user_id = g.current_user.id

    tasks = Task.query.filter(
        db.or_(
            Task.created_by == user_id,
            Task.assigned_to == user_id
        )
    ).order_by(Task.created_at.desc()).all()

    return jsonify({
        "count": len(tasks),
        "tasks": [task_to_dict(task) for task in tasks]
    }), 200


# GET SINGLE TASK
@tasks_bp.route("/<int:task_id>", methods=["GET"])
@token_required
def get_task(task_id):
    task = db.session.get(Task, task_id)

    if not task:
        return jsonify({"error": "Task not found"}), 404

    if task.created_by != g.current_user.id and task.assigned_to != g.current_user.id:
        return jsonify({"error": "Permission denied"}), 403

    return jsonify({"task": task_to_dict(task)}), 200


# UPDATE TASK
@tasks_bp.route("/<int:task_id>", methods=["PUT"])
@token_required
def update_task(task_id):
    task = db.session.get(Task, task_id)

    if not task:
        return jsonify({"error": "Task not found"}), 404

    current_user_id = g.current_user.id

    if task.created_by != current_user_id and task.assigned_to != current_user_id:
        return jsonify({"error": "Permission denied"}), 403

    data = request.get_json(silent=True) or {}

    # Assigned user can update only task status
    if task.assigned_to == current_user_id and task.created_by != current_user_id:
        if set(data.keys()) != {"status"}:
            return jsonify({
                "error": "Assigned users can only update task status"
            }), 403

        if data["status"] not in ["Pending", "In Progress", "Completed"]:
            return jsonify({"error": "Invalid status"}), 400

        task.status = data["status"]
        db.session.commit()

        return jsonify({
            "message": "Task status updated successfully",
            "task": task_to_dict(task)
        }), 200

    # Task creator can update all task details
    if "title" in data:
        title = data["title"]
        if not isinstance(title, str) or not title.strip():
            return jsonify({"error": "Title cannot be empty"}), 400
        task.title = title.strip()

    if "description" in data:
        if not isinstance(data["description"], str):
            return jsonify({"error": "Description must be text"}), 400
        task.description = data["description"].strip()

    if "priority" in data:
        if data["priority"] not in ["Low", "Medium", "High"]:
            return jsonify({"error": "Invalid priority"}), 400
        task.priority = data["priority"]

    if "status" in data:
        if data["status"] not in ["Pending", "In Progress", "Completed"]:
            return jsonify({"error": "Invalid status"}), 400
        task.status = data["status"]

    if "due_date" in data:
        try:
            task.due_date = (
                date.fromisoformat(data["due_date"])
                if data["due_date"] else None
            )
        except (ValueError, TypeError):
            return jsonify({"error": "Invalid due date. Use YYYY-MM-DD"}), 400

    if "assigned_to" in data:
        assignee_id = data["assigned_to"]

        if assignee_id is not None:
            if not isinstance(assignee_id, int) or isinstance(assignee_id, bool):
                return jsonify({"error": "Invalid assigned user ID"}), 400

            if not db.session.get(User, assignee_id):
                return jsonify({"error": "Assigned user not found"}), 404

        task.assigned_to = assignee_id

    db.session.commit()

    return jsonify({
        "message": "Task updated successfully",
        "task": task_to_dict(task)
    }), 200
# DELETE TASK
@tasks_bp.route("/<int:task_id>", methods=["DELETE"])
@token_required
def delete_task(task_id):
    task = db.session.get(Task, task_id)

    if not task:
        return jsonify({"error": "Task not found"}), 404

    if task.created_by != g.current_user.id:
        return jsonify({"error": "Permission denied"}), 403

    db.session.delete(task)
    db.session.commit()

    return jsonify({
        "message": "Task deleted successfully"
    }), 200
# DASHBOARD STATISTICS
@tasks_bp.route("/dashboard", methods=["GET"])
@token_required
def dashboard_stats():
    user_id = g.current_user.id

    tasks = Task.query.filter(
        db.or_(
            Task.created_by == user_id,
            Task.assigned_to == user_id
        )
    ).all()

    total_tasks = len(tasks)

    pending_tasks = sum(
        1 for task in tasks if task.status == "Pending"
    )

    in_progress_tasks = sum(
        1 for task in tasks if task.status == "In Progress"
    )

    completed_tasks = sum(
        1 for task in tasks if task.status == "Completed"
    )

    high_priority_tasks = sum(
        1 for task in tasks if task.priority == "High"
    )

    return jsonify({
        "total_tasks": total_tasks,
        "pending_tasks": pending_tasks,
        "in_progress_tasks": in_progress_tasks,
        "completed_tasks": completed_tasks,
        "high_priority_tasks": high_priority_tasks
    }), 200