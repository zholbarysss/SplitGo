const API_URL = window.location.origin;

export function getToken() {
    return sessionStorage.getItem("splitgo_token");
}

export function setToken(token) {
    sessionStorage.setItem("splitgo_token", token);
}

export function removeToken() {
    sessionStorage.removeItem("splitgo_token");
}

export async function api(
    path,
    method = "GET",
    body = null
) {
    const headers = {};

    const token = getToken();

    if (token) {
        headers.Authorization = `Bearer ${token}`;
    }

    const options = {
        method,
        headers
    };

    if (body !== null) {

        if (
            body instanceof FormData ||
            body instanceof URLSearchParams
        ) {
            options.body = body;
        } else {
            headers["Content-Type"] = "application/json";
            options.body = JSON.stringify(body);
        }
    }

    let response;
    const attempts = method === "GET" ? 2 : 1;
    for (let i = 0; i < attempts; i++) {
        const controller = new AbortController();
        const timer = setTimeout(() => controller.abort(), 20000);
        try {
            response = await fetch(`${API_URL}${path}`, {...options, signal: controller.signal});
            if (![502, 503, 504].includes(response.status) || i === attempts - 1) break;
        } catch (error) {
            if (i === attempts - 1) throw new Error("Connection unavailable. Please retry.");
        } finally { clearTimeout(timer); }
        await new Promise(resolve => setTimeout(resolve, 400));
    }

    if (!response.ok) {

        let message = `Request failed: ${response.status}`;

        try {
            const error = await response.json();

            message = Array.isArray(error.detail)
                ? error.detail.map(item => item.msg).join(", ")
                : error.detail || message;

        } catch {
            // Non-JSON error response.
        }

        if (
            response.status === 401 &&
            path !== "/auth/login" && path !== "/auth/register" &&
            token && token === getToken()
        ) {
            removeToken();

            window.dispatchEvent(
                new Event("session-expired")
            );
        }

        throw new Error(message);
    }

    if (response.status === 204) {
        return null;
    }

    const contentType =
        response.headers.get("content-type") || "";

    if (contentType.includes("application/json")) {
        return response.json();
    }

    return response.blob();
}

export const API = {
    get: path => api(path),

    post: (path, body) =>
        api(path, "POST", body),

    put: (path, body) =>
        api(path, "PUT", body),

    patch: (path, body) =>
        api(path, "PATCH", body),

    delete: path =>
        api(path, "DELETE")
};