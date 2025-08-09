// const video = document.getElementById('video');
// const canvas = document.getElementById('canvas');
// const photoInput = document.getElementById('photo');

// navigator.mediaDevices.getUserMedia({ video: true })
//     .then(stream => video.srcObject = stream)
//     .catch(err => console.error("Webcam error:", err));

// function takePhoto() {
//     const context = canvas.getContext('2d');
//     context.drawImage(video, 0, 0, canvas.width, canvas.height);
//     photoInput.value = canvas.toDataURL('image/png');
// }

// function capturePhoto() {
//     if (!photoInput.value) {
//         alert("Please take a photo before submitting.");
//         return false;
//     }
//     return true;
// }
const video = document.getElementById('video');
const canvas = document.getElementById('canvas');
const photoInput = document.getElementById('photo');

navigator.mediaDevices.getUserMedia({ video: true })
    .then(stream => video.srcObject = stream)
    .catch(err => console.error("Webcam error:", err));

function takePhoto() {
    const context = canvas.getContext('2d');
    context.drawImage(video, 0, 0, canvas.width, canvas.height);
    const imageData = canvas.toDataURL('image/png');
    photoInput.value = imageData;

    // Show preview
    const preview = document.getElementById('photoPreview');
    preview.src = imageData;
    preview.style.display = 'block';
}


function capturePhoto() {
    if (!photoInput.value || photoInput.value.trim() === '') {
        alert("⚠️ Please take a photo before submitting.");
        return false; // ❌ prevent form submission
    }
    return true; // ✅ allow form submission
}

