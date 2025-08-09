const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
let recognition;
let isListening = false;

if (SpeechRecognition) {
    recognition = new SpeechRecognition();
    recognition.continuous = false;
    recognition.lang = 'en-US';
    recognition.interimResults = false;

    recognition.onresult = (event) => {
        const transcript = event.results[0][0].transcript;
        const feedbackBox = document.getElementById('feedback');
        feedbackBox.value += (feedbackBox.value ? ' ' : '') + transcript;
    };

    recognition.onend = () => {
        stopRecognition();
    };

    recognition.onerror = (event) => {
        alert('Error occurred: ' + event.error);
        stopRecognition();
    };
}

function toggleRecognition() {
    if (!SpeechRecognition) {
        alert("Speech recognition is not supported in this browser.");
        return;
    }

    if (!isListening) {
        recognition.start();
        isListening = true;
        document.getElementById('micBtn').textContent = '🛑 Stop';
    } else {
        stopRecognition();
    }
}

function stopRecognition() {
    if (recognition && isListening) {
        recognition.stop();
        isListening = false;
        document.getElementById('micBtn').textContent = '🎤 Speak';
    }
}
