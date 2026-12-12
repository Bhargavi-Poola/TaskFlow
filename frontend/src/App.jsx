import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";

import Login from "./pages/Login";
import Register from "./pages/Register";
import Dashboard from "./pages/Dashboard";

function HomeRoute() {
    const isLoggedIn = Boolean(localStorage.getItem("taskflow_token"));

    return isLoggedIn
        ? <Navigate to="/dashboard" replace />
        : <Login />;
}

function DashboardRoute() {
    const isLoggedIn = Boolean(localStorage.getItem("taskflow_token"));

    return isLoggedIn
        ? <Dashboard />
        : <Navigate to="/" replace />;
}

function App() {
    return (
        <BrowserRouter>
            <Routes>
                <Route path="/" element={<HomeRoute />} />
                <Route path="/register" element={<Register />} />
                <Route path="/dashboard" element={<DashboardRoute />} />
            </Routes>
        </BrowserRouter>
    );
}

export default App;