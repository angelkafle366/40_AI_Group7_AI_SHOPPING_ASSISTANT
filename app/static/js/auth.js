
document.addEventListener("DOMContentLoaded", function () {

    // REGISTER
    const registerForm = document.getElementById("register-form");

    if (registerForm) {
        registerForm.addEventListener("submit", async function (event) {
            event.preventDefault();

            const message = document.getElementById("auth-message");

            const data = {
                full_name: document.getElementById("full_name").value.trim(),
                business_name: document.getElementById("business_name").value.trim(),
                business_type: document.getElementById("business_type").value.trim(),
                business_description: document.getElementById("business_description").value.trim(),
                email: document.getElementById("email").value.trim(),
                password: document.getElementById("password").value
            };

            try {
                const response = await fetch("/api/users/register", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify(data)
                });

                const result = await response.json();

                if (!response.ok) {
                    message.textContent = result.message || "Registration failed.";
                    return;
                }

                message.textContent = "Account created successfully! Redirecting to login...";

                setTimeout(function () {
                    window.location.href = "/login";
                }, 1500);

            } catch (error) {
                message.textContent = "Could not connect to the server.";
            }
        });
    }


    // LOGIN
    const loginForm = document.getElementById("login-form");

    if (loginForm) {
        loginForm.addEventListener("submit", async function (event) {
            event.preventDefault();

            const message = document.getElementById("auth-message");

            const data = {
                email: document.getElementById("email").value.trim(),
                password: document.getElementById("password").value
            };

            try {
                const response = await fetch("/api/users/login", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify(data)
                });

                const result = await response.json();

                if (!response.ok) {
                    message.textContent = result.message || "Login failed.";
                    return;
                }

                message.textContent = "Login successful!";

                if (result.user.role === "admin") {
                   window.location.href = "/admin/dashboard";
                } else {
                   window.location.href = "/dashboard";
                }

            } catch (error) {
                message.textContent = "Could not connect to the server.";
            }
        });
    }

});
