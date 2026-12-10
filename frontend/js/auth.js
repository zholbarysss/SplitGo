import {
    API,
    setToken,
    removeToken,
    getToken
} from "./api.js";

import {
    $,
    toast
} from "./utils.js";

export async function login(username, password) {

    const body = new URLSearchParams();

    body.set("username", username);
    body.set("password", password);

    const response = await API.post(
        "/auth/login",
        body
    );

    setToken(response.access_token);

    return API.get("/auth/me");
}

export async function register(data) {

    return API.post("/auth/register", data);
}

export async function restoreSession() {

    if (!getToken()) {
        return null;
    }

    try {
        return await API.get("/auth/me");

    } catch (error) {
        if (!getToken()) return null;
        throw error;
    }
}

export function logout() {

    removeToken();

    window.location.reload();
}

export function initAuth(onSuccess) {

    $("#show-register").onclick = () => {

        $("#login-form").hidden = true;
        $("#register-form").hidden = false;
        $("#auth-error").textContent = "";
    };

    $("#show-login").onclick = () => {

        $("#register-form").hidden = true;
        $("#login-form").hidden = false;
        $("#auth-error").textContent = "";
    };

    $("#login-form").onsubmit = async event => {

        event.preventDefault();

        const form = event.currentTarget;
        const button = form.querySelector(
            "button[type='submit'], button:not([type])"
        );

        button.disabled = true;
        $("#auth-error").textContent = "";

        const data = new FormData(form);

        try {

            const user = await login(
                data.get("username"),
                data.get("password")
            );

            await onSuccess(user);

        } catch (error) {

            $("#auth-error").textContent = error.message;

        } finally {

            button.disabled = false;
        }
    };

    $("#register-form").onsubmit = async event => {

        event.preventDefault();

        const form = event.currentTarget;

        const data = Object.fromEntries(
            new FormData(form)
        );

        try {

            await register(data);

            toast("Account created successfully");

            const user = await login(
                data.username,
                data.password
            );

            await onSuccess(user);

        } catch (error) {

            $("#auth-error").textContent = error.message;
        }
    };

    $("#logout-button").onclick = logout;

    window.addEventListener(
        "session-expired",
        logout
    );
}