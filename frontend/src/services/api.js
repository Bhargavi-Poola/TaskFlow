import axios from "axios";

const API = axios.create({
    baseURL: import.meta.env.VITE_API_URL ||
        (import.meta.env.PROD ? "/api" : "http://127.0.0.1:5000/api"),
    headers: {
        "Content-Type": "application/json"
    }
});

API.interceptors.request.use(
    (config) => {
        const token = localStorage.getItem("taskflow_token");

        if (token) {
            config.headers.Authorization = `Bearer ${token}`;
        }

        return config;
    },
    (error) => Promise.reject(error)
);

export default API;
