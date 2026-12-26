
const API_URL = document.getElementById("apiUrl");
const API_KEY = document.getElementById("apiKey");

const messagesDiv = document.getElementById("messages");
const sessionList = document.getElementById("sessionList");
const messageInput = document.getElementById("messageInput");

const chatForm = document.getElementById("chatForm");
const sendBtn = document.getElementById("sendBtn");
const status = document.getElementById("status");
const errorMessage = document.getElementById("errorMessage");

let currentSessionId = null;
let sessions = JSON.parse(
    localStorage.getItem("chatSessions") || "[]"
);

// Load saved settings
API_URL.value = localStorage.getItem("apiUrl") ||
    "http://127.0.0.1:8000";

API_KEY.value = localStorage.getItem("apiKey") || "";

// API headers
function getHeaders() {
    return {
        "Content-Type": "application/json",
        "X-API-Key": API_KEY.value.trim()
    };
}

// Save settings
document.getElementById("saveSettings")
    .addEventListener("click", () => {

        localStorage.setItem("apiUrl", API_URL.value.trim());
        localStorage.setItem("apiKey", API_KEY.value);

        showStatus("Settings saved");
    });

// Show status
function showStatus(message) {
    status.textContent = message;
}

// Display errors
function showError(message) {
    errorMessage.textContent = message;
}

// Clear chat
function clearMessages() {
    messagesDiv.innerHTML = "";
}

// Add message
function addMessage(role, content) {

    const div = document.createElement("div");

    div.className = "message " + role;

    const heading = document.createElement("strong");
    heading.textContent =
        role === "user" ? "You: " : "AI: ";

    const contentSpan = document.createElement("span");
    contentSpan.textContent = content;

    div.appendChild(heading);
    div.appendChild(contentSpan);

    messagesDiv.appendChild(div);

    messagesDiv.scrollTop = messagesDiv.scrollHeight;

    return contentSpan;
}

// Save sessions in browser
function saveSessions() {
    localStorage.setItem(
        "chatSessions",
        JSON.stringify(sessions)
    );
}

// Display session list
function renderSessions() {

    sessionList.innerHTML = "";

    sessions.forEach(session => {

        const div = document.createElement("div");

        div.className = "session-item";

        div.textContent = session.title ||
            "Chat " + session.id.substring(0, 8);

        div.addEventListener("click", () => {
            openSession(session.id);
        });

        sessionList.appendChild(div);
    });
}

// Create new session
async function createSession() {

    const response = await fetch(
        API_URL.value.trim() + "/sessions",
        {
            method: "POST",
            headers: getHeaders()
        }
    );

    if (!response.ok) {
        throw new Error(
            "Session creation failed: " + response.status
        );
    }

    const data = await response.json();

    currentSessionId = data.id;

    sessions.unshift({
        id: data.id,
        title: "New Chat"
    });

    saveSessions();
    renderSessions();
    clearMessages();

    return data.id;
}

// Load previous messages
async function openSession(sessionId) {

    currentSessionId = sessionId;

    clearMessages();
    showError("");
    showStatus("Loading history...");

    try {

        const response = await fetch(
            `${API_URL.value.trim()}/sessions/${sessionId}/messages`,
            {
                method: "GET",
                headers: getHeaders()
            }
        );

        if (!response.ok) {
            throw new Error(
                "Unable to load messages: " + response.status
            );
        }

        const history = await response.json();

        history.forEach(message => {

            addMessage(
                message.role === "user" ? "user" : "assistant",
                message.content
            );

        });

        showStatus("Ready");

    } catch (error) {

        showError(error.message);
        showStatus("Error");
    }
}

// New chat button
document.getElementById("newChatBtn")
    .addEventListener("click", async () => {

        try {

            showError("");
            showStatus("Creating session...");

            await createSession();

            showStatus("Ready");

        } catch (error) {

            showError(error.message);
            showStatus("Error");
        }
    });

// Send message and receive streaming response
chatForm.addEventListener("submit", async (event) => {

    event.preventDefault();

    const message = messageInput.value.trim();

    if (!message) return;

    if (!API_KEY.value.trim()) {
        showError("Please enter your API key in settings.");
        return;
    }

    sendBtn.disabled = true;
    messageInput.disabled = true;

    showError("");
    showStatus("Thinking...");

    try {

        // Create session automatically if needed
        if (!currentSessionId) {
            await createSession();
        }

        addMessage("user", message);

        messageInput.value = "";

        const aiMessage = addMessage("assistant", "");

        const response = await fetch(
            `${API_URL.value.trim()}/sessions/${currentSessionId}/chat`,
            {
                method: "POST",
                headers: getHeaders(),
                body: JSON.stringify({
                    message: message
                })
            }
        );

        if (!response.ok) {

            let detail = "";

            try {
                const data = await response.json();
                detail = data.detail || "";
            } catch (_) {
                detail = "";
            }

            if (response.status === 429) {
                throw new Error(
                    "Rate limit exceeded. Please wait and try again."
                );
            }

            if (response.status === 401 ||
                response.status === 403) {
                throw new Error(
                    "Invalid API key. Check your settings."
                );
            }

            throw new Error(
                detail || "API error: " + response.status
            );
        }

        if (!response.body) {
            throw new Error("Streaming response is unavailable.");
        }

        // Read streaming response
        const reader = response.body.getReader();

        const decoder = new TextDecoder();

        let fullResponse = "";

        while (true) {

            const { done, value } = await reader.read();

            if (done) break;

            const chunk = decoder.decode(value, {
                stream: true
            });

            fullResponse += chunk;

            aiMessage.textContent = fullResponse;

            messagesDiv.scrollTop =
                messagesDiv.scrollHeight;
        }

        fullResponse += decoder.decode();

        aiMessage.textContent = fullResponse;

        showStatus("Completed");

        // Update session title
        const session = sessions.find(
            item => item.id === currentSessionId
        );

        if (session && session.title === "New Chat") {
            session.title = message.substring(0, 30);
            saveSessions();
            renderSessions();
        }

    } catch (error) {

        showError(error.message);
        showStatus("Error");

    } finally {

        sendBtn.disabled = false;
        messageInput.disabled = false;
        messageInput.focus();

    }
});

// Initial session list
renderSessions();