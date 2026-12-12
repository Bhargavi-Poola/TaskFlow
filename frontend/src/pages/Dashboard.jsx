import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import API from "../services/api";

const initialForm = {
    title: "",
    description: "",
    priority: "Medium",
    status: "Pending",
    due_date: "",
    assigned_to: ""
};

function Dashboard() {
    const navigate = useNavigate();

    const [stats, setStats] = useState({});
    const [tasks, setTasks] = useState([]);
    const [users, setUsers] = useState([]);
    const [form, setForm] = useState(initialForm);
    const [editingId, setEditingId] = useState(null);
    const [error, setError] = useState("");
    const [message, setMessage] = useState("");

    const currentUser = JSON.parse(
        localStorage.getItem("taskflow_user") || "{}"
    );

    const loadDashboard = async () => {
        try {
            const [statsResponse, tasksResponse, usersResponse] =
                await Promise.all([
                    API.get("/tasks/dashboard"),
                    API.get("/tasks/"),
                    API.get("/auth/users")
                ]);

            setStats(statsResponse.data);
            setTasks(tasksResponse.data.tasks);
            setUsers(usersResponse.data.users);
            setError("");
        } catch (err) {
            setError(err.response?.data?.error || "Unable to load dashboard");
        }
    };

    useEffect(() => {
        loadDashboard();
    }, []);

    const handleChange = (e) => {
        setForm({
            ...form,
            [e.target.name]: e.target.value
        });
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError("");
        setMessage("");

        const taskData = {
            ...form,
            assigned_to: form.assigned_to
                ? Number(form.assigned_to)
                : null
        };

        try {
            if (editingId) {
                await API.put(`/tasks/${editingId}`, taskData);
                setMessage("Task updated successfully!");
            } else {
                await API.post("/tasks/", taskData);
                setMessage("Task created successfully!");
            }

            setForm(initialForm);
            setEditingId(null);
            await loadDashboard();
        } catch (err) {
            setError(err.response?.data?.error || "Unable to save task");
        }
    };

    const handleEdit = (task) => {
        setEditingId(task.id);
        setForm({
            title: task.title,
            description: task.description || "",
            priority: task.priority,
            status: task.status,
            due_date: task.due_date || "",
            assigned_to: task.assigned_to
                ? String(task.assigned_to)
                : ""
        });

        window.scrollTo({ top: 0, behavior: "smooth" });
    };

    const handleDelete = async (taskId) => {
        if (!window.confirm("Are you sure you want to delete this task?")) {
            return;
        }

        try {
            await API.delete(`/tasks/${taskId}`);
            setMessage("Task deleted successfully!");
            await loadDashboard();
        } catch (err) {
            setError(err.response?.data?.error || "Unable to delete task");
        }
    };

    const handleLogout = () => {
        localStorage.removeItem("taskflow_token");
        localStorage.removeItem("taskflow_user");
        navigate("/");
    };

    const getUserName = (userId) => {
        const user = users.find((item) => item.id === userId);
        return user ? user.name : "Not assigned";
    };

    return (
        <div className="dashboard-container">
            <header className="dashboard-header">
                <div>
                    <h1>TaskFlow</h1>
                    <p>Task Management Dashboard</p>
                </div>
                <button onClick={handleLogout}>Logout</button>
            </header>

            <main className="dashboard-content">
                <h2>Dashboard Overview</h2>

                {error && <p className="error">{error}</p>}
                {message && <p className="success">{message}</p>}

                <div className="stats-grid">
                    <div className="stat-card">
                        <h3>Total Tasks</h3>
                        <p>{stats.total_tasks ?? 0}</p>
                    </div>
                    <div className="stat-card">
                        <h3>Pending</h3>
                        <p>{stats.pending_tasks ?? 0}</p>
                    </div>
                    <div className="stat-card">
                        <h3>In Progress</h3>
                        <p>{stats.in_progress_tasks ?? 0}</p>
                    </div>
                    <div className="stat-card">
                        <h3>Completed</h3>
                        <p>{stats.completed_tasks ?? 0}</p>
                    </div>
                    <div className="stat-card">
                        <h3>High Priority</h3>
                        <p>{stats.high_priority_tasks ?? 0}</p>
                    </div>
                </div>

                <section className="form-section">
                    <h2>{editingId ? "Edit Task" : "Create New Task"}</h2>

                    <form onSubmit={handleSubmit}>
                        <input
                            type="text"
                            name="title"
                            placeholder="Task Title"
                            value={form.title}
                            onChange={handleChange}
                            required
                        />

                        <textarea
                            name="description"
                            placeholder="Task Description"
                            value={form.description}
                            onChange={handleChange}
                        />

                        <select
                            name="priority"
                            value={form.priority}
                            onChange={handleChange}
                        >
                            <option value="Low">Low Priority</option>
                            <option value="Medium">Medium Priority</option>
                            <option value="High">High Priority</option>
                        </select>

                        <select
                            name="status"
                            value={form.status}
                            onChange={handleChange}
                        >
                            <option value="Pending">Pending</option>
                            <option value="In Progress">In Progress</option>
                            <option value="Completed">Completed</option>
                        </select>

                        <label>Assign To</label>
                        <select
                            name="assigned_to"
                            value={form.assigned_to}
                            onChange={handleChange}
                        >
                            <option value="">Myself / Not assigned</option>
                            {users
                                .filter((user) => user.id !== currentUser.id)
                                .map((user) => (
                                    <option key={user.id} value={user.id}>
                                        {user.name} ({user.email})
                                    </option>
                                ))}
                        </select>

                        <input
                            type="date"
                            name="due_date"
                            value={form.due_date}
                            onChange={handleChange}
                        />

                        <button type="submit">
                            {editingId ? "Update Task" : "Create Task"}
                        </button>

                        {editingId && (
                            <button
                                type="button"
                                onClick={() => {
                                    setEditingId(null);
                                    setForm(initialForm);
                                }}
                            >
                                Cancel
                            </button>
                        )}
                    </form>
                </section>

                <section className="tasks-section">
                    <h2>My Tasks</h2>

                    {tasks.length === 0 ? (
                        <p>No tasks available. Create your first task!</p>
                    ) : (
                        <div className="task-list">
                            {tasks.map((task) => (
                                <div className="task-card" key={task.id}>
                                    <h3>{task.title}</h3>
                                    <p>{task.description}</p>
                                    <p>     Status: {task.status} </p>
{task.assigned_to === currentUser.id &&
    task.created_by !== currentUser.id && (
        <select
            value={task.status}
            onChange={async (e) => {
                try {
                    await API.put(`/tasks/${task.id}`, {
                        status: e.target.value
                    });

                    setMessage("Task status updated successfully!");
                    await loadDashboard();

                } catch (err) {
                    setError(
                        err.response?.data?.error ||
                        "Unable to update task status"
                    );
                }
            }}
        >
            <option value="Pending">Pending</option>
            <option value="In Progress">In Progress</option>
            <option value="Completed">Completed</option>
        </select>
    )}
                                    <p>Priority: {task.priority}</p>
                                    <p>Due Date: {task.due_date || "Not set"}</p>
                                    <p>Assigned To: {getUserName(task.assigned_to)}</p>

                                    {task.created_by === currentUser.id && (
                                        <>
                                            <button onClick={() => handleEdit(task)}>
                                                Edit
                                            </button>

                                            <button onClick={() => handleDelete(task.id)}>
                                                Delete
                                            </button>
                                        </>
                                    )}
                                </div>
                            ))}
                        </div>
                    )}
                </section>
            </main>
        </div>
    );
}

export default Dashboard;