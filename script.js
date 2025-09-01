const API_BASE = "http://127.0.0.1:5000";

// Initialisation quand le DOM est chargé
document.addEventListener('DOMContentLoaded', function() {
    // Suggestions de questions
    const suggestionChips = document.querySelectorAll('.suggestion-chip');
    suggestionChips.forEach(chip => {
        chip.addEventListener('click', () => {
            document.getElementById('bs-input').value = chip.getAttribute('data-query');
            sendMsg();
        });
    });

    // Événements pour l'envoi de messages
    document.getElementById("bs-send").addEventListener("click", sendMsg);
    document.getElementById("bs-input").addEventListener("keydown", (e) => {
        if (e.key === "Enter") sendMsg();
    });
});

function addMessage(who, text, isBot = false) {
    const messagesContainer = document.getElementById("bs-messages");
    const messageDiv = document.createElement("div");
    messageDiv.className = `message ${isBot ? 'bot-message' : 'user-message'}`;
    
    if (isBot) {
        messageDiv.innerHTML = `
        <div class="message-info">
            <img src="media/avatar babysitter.jpg" alt="Bot" class="avatar">
            <strong>Assistante</strong>
        </div>
        <div class="message-text">${text}</div>
        `;
    } else {
        messageDiv.innerHTML = `
        <div class="message-info">
            <strong>Vous</strong>
        </div>
        <div class="message-text">${text}</div>
        `;
    }
    
    messagesContainer.appendChild(messageDiv);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function showTypingIndicator() {
    document.getElementById('typing-indicator').style.display = 'flex';
    document.getElementById('bs-messages').scrollTop = document.getElementById('bs-messages').scrollHeight;
}

function hideTypingIndicator() {
    document.getElementById('typing-indicator').style.display = 'none';
}

async function sendMsg() {
    const input = document.getElementById("bs-input");
    const msg = input.value.trim();
    if (!msg) return;
    
    addMessage("Vous", msg, false);
    input.value = "";
    
    // Montrer l'indicateur de frappe
    showTypingIndicator();
    
    try {
        const response = await fetch(`${API_BASE}/chat`, {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({ message: msg })
        });
        
        // Simuler un délai de réponse plus naturel
        setTimeout(async () => {
            hideTypingIndicator();
            
            if (response.ok) {
                const data = await response.json();
                addMessage("Bot", data.response || "Désolé, je n'ai pas compris. Pouvez-vous reformuler?", true);
            } else {
                addMessage("Bot", "Désolé, une erreur s'est produite. Veuillez réessayer.", true);
            }
        }, 1000);
    } catch (e) {
        hideTypingIndicator();
        addMessage("Bot", "⚠️ Le serveur du chatbot n'est pas disponible pour le moment. Veuillez réessayer plus tard.", true);
        console.error("Erreur de connexion:", e);
    }
}