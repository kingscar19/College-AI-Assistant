async function sendMessage() {

    const input = document.getElementById('user-input');
    const message = input.value.trim();

    if (!message) return;

    addMessage(message, 'user-message');

    input.value = '';

    document.getElementById('typing').style.display = 'block';

    const response = await fetch('/chat', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            message: message
        })
    });

    const data = await response.json();

    document.getElementById('typing').style.display = 'none';

    addMessage(data.reply, 'bot-message');
}

function addMessage(text, className) {

    const chatBox = document.getElementById('chat-box');

    const div = document.createElement('div');

    div.classList.add('message', className);

    const time = new Date().toLocaleTimeString([], {
        hour: '2-digit',
        minute: '2-digit'
    });

    div.innerHTML = `
        <p>${text}</p>
        <span class="timestamp">${time}</span>
    `;

    chatBox.appendChild(div);

    chatBox.scrollTop = chatBox.scrollHeight;
}

function quickQuestion(question) {

    document.getElementById('user-input').value = question;

    sendMessage();
}

function showHelp() {

    addMessage(
        'You can ask questions related to admissions, placements, hostel, fees, exams, departments, scholarships, transport, library, coding, AI, and campus facilities.',
        'bot-message'
    );
}

// ENTER KEY SUPPORT

document.getElementById('user-input').addEventListener('keypress', function(event) {

    if (event.key === 'Enter') {
        sendMessage();
    }
});

// DARK MODE
const darkToggle = document.getElementById('darkToggle');

const body = document.body;

// Load saved mode

if (localStorage.getItem('theme') === 'dark') {

    body.classList.add('dark-mode');

    darkToggle.checked = true;
}

darkToggle.addEventListener('change', () => {

    body.classList.toggle('dark-mode');

    if (body.classList.contains('dark-mode')) {

        localStorage.setItem('theme', 'dark');

    } else {

        localStorage.setItem('theme', 'light');
    }
});