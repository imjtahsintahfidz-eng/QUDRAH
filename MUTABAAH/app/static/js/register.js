document.addEventListener('DOMContentLoaded', function() {
    const registerForm = document.getElementById('registerForm');
    
    let errorMessage = document.getElementById('error-message');
    if (!errorMessage) {
        errorMessage = document.createElement('div');
        errorMessage.id = 'error-message';
        errorMessage.className = 'alert alert-error';
        errorMessage.style.display = 'none';
        registerForm.insertBefore(errorMessage, registerForm.firstChild);
    }

    registerForm.addEventListener('submit', function(event) {
        const username = document.getElementById('username').value;
        const email = document.getElementById('email').value;
        const password = document.getElementById('password').value;
        const kodeRahasia = document.getElementById('kode_rahasia').value;

        errorMessage.style.display = 'none';
        errorMessage.innerText = '';

        const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

        if (username.trim() === '' || email.trim() === '' || password.trim() === '' || kodeRahasia.trim() === '') {
            event.preventDefault();
            errorMessage.innerText = 'Mohon maaf, semua kolom di atas wajib diisi!';
            errorMessage.style.display = 'block';
        } 
        else if (username.includes(' ')) {
            event.preventDefault();
            errorMessage.innerText = 'Username tidak boleh mengandung spasi!';
            errorMessage.style.display = 'block';
        }
        else if (!emailPattern.test(email)) {
            event.preventDefault();
            errorMessage.innerText = 'Format email tidak valid! Pastikan menyertakan tanda @ dan domain yang benar.';
            errorMessage.style.display = 'block';
        }
        else if (password.length < 5) {
            event.preventDefault();
            errorMessage.innerText = 'Keamanan: Password harus terdiri dari minimal 5 karakter.';
            errorMessage.style.display = 'block';
        }
    });
});