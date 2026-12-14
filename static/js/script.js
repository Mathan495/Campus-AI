
// Mobile navigation
const menuToggle = document.getElementById("menuToggle");
const navLinks = document.getElementById("navLinks");

if (menuToggle && navLinks) {
    menuToggle.addEventListener("click", () => {
        navLinks.classList.toggle("active");
    });

    navLinks.querySelectorAll("a").forEach(link => {
        link.addEventListener("click", () => {
            navLinks.classList.remove("active");
        });
    });
}

// Registration form validation
const registerForm = document.getElementById("registerForm");

if (registerForm) {
    registerForm.addEventListener("submit", function(event) {
        event.preventDefault();

        const password = document.getElementById("password").value;
        const confirmPassword = document.getElementById("confirmPassword").value;
        const message = document.getElementById("formMessage");

        if (password.length < 8) {
            message.textContent = "Password must contain at least 8 characters.";
            return;
        }

        if (password !== confirmPassword) {
            message.textContent = "Passwords do not match.";
            return;
        }

        message.textContent = "Frontend validation successful! Django registration will be connected in Step 4.";
        message.style.color = "green";
    });
}

// Login form demonstration
const loginForm = document.getElementById("loginForm");

if (loginForm) {
    loginForm.addEventListener("submit", function(event) {
        event.preventDefault();

        const message = document.getElementById("formMessage");

        message.textContent = "Frontend form validated. Real authentication will be added in Step 4.";
        message.style.color = "#2563eb";
    });
}


// chatbot js

const chatbotToggle = document.getElementById("chatbotToggle");
const chatbotWidget = document.getElementById("chatbotWidget");
const chatbotClose = document.getElementById("chatbotClose");
const chatbotFrame = document.getElementById("chatbotFrame");

chatbotToggle.addEventListener("click", function () {
    chatbotWidget.classList.toggle("active");
});

chatbotClose.addEventListener("click", function () {
    chatbotWidget.classList.remove("active");
});

function openChatbot() {
    chatbotWidget.classList.add("active");
    chatbotToggle.setAttribute("aria-expanded", "true");

    // Load chatbot only when the student opens it.
    if (!chatbotFrame.src) {
        chatbotFrame.src = chatbotFrame.dataset.src;
    }
}

function closeChatbot() {
    chatbotWidget.classList.remove("active");
    chatbotToggle.setAttribute("aria-expanded", "false");
}

chatbotToggle.addEventListener("click", () => {
    if (chatbotWidget.classList.contains("active")) {
        closeChatbot();
    } else {
        openChatbot();
    }
});

chatbotClose.addEventListener("click", closeChatbot);
