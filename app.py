from flask import Flask, request, jsonify
import threading

# Vercel will look for a WSGI application object named 'app' in this file.
app = Flask(__name__)

# In-memory data store. This will reset on new deployments or when the
# serverless instance 'wakes up' after being idle. A database is needed for persistence.
todos_db = [
    {"id": 1, "task": "Learn about serverless Flask", "completed": True},
    {"id": 2, "task": "Deploy project to Vercel", "completed": False},
]

# A lock for thread-safe operations on the next_id
id_lock = threading.Lock()
# Find the max ID from the initial list and start from the next number
next_id = max(todo['id'] for todo in todos_db) + 1 if todos_db else 1

# --- API Endpoints ---

@app.route('/api/todos', methods=['GET'])
def get_todos():
    """Returns the list of all todos."""
    return jsonify(todos_db)

@app.route('/api/todos', methods=['POST'])
def add_todo():
    """Adds a new todo to the list."""
    global next_id
    if not request.json or 'task' not in request.json:
        return jsonify({"error": "Missing 'task' in request body"}), 400

    new_task = request.json['task']

    with id_lock:
        new_todo = {
            "id": next_id,
            "task": new_task,
            "completed": False
        }
        next_id += 1
    
    todos_db.append(new_todo)
    return jsonify(new_todo), 201

@app.route('/api/todos/<int:todo_id>', methods=['PUT'])
def update_todo(todo_id):
    """Updates an existing todo (e.g., marks it as complete)."""
    todo = next((t for t in todos_db if t['id'] == todo_id), None)
    
    if todo is None:
        return jsonify({"error": "Todo not found"}), 404

    update_data = request.json
    todo['task'] = update_data.get('task', todo['task'])
    todo['completed'] = update_data.get('completed', todo['completed'])
    
    return jsonify(todo)

@app.route('/api/todos/<int:todo_id>', methods=['DELETE'])
def delete_todo(todo_id):
    """Deletes a todo from the list."""
    global todos_db
    todo = next((t for t in todos_db if t['id'] == todo_id), None)

    if todo is None:
        return jsonify({"error": "Todo not found"}), 404
        
    todos_db = [t for t in todos_db if t['id'] != todo_id]
    
    return jsonify({"success": True, "message": f"Todo with ID {todo_id} deleted."})

# A root route to confirm the API is running
@app.route('/', methods=['GET'])
def home():
    return "<h1>Flask Todo API</h1><p>The API is running. Use the /api/todos endpoint.</p>"