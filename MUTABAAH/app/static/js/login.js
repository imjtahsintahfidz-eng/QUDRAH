document.addEventListener('DOMContentLoaded', function() {
    const loginForm = document.getElementById('loginForm');
    
    // Auto-create elemen pesan error jika belum tersedia di HTML
    let errorMessage = document.getElementById('error-message');
    if (!errorMessage) {
        errorMessage = document.createElement('div');
        errorMessage.id = 'error-message';
        errorMessage.className = 'alert alert-error';
        errorMessage.style.display = 'none';
        loginForm.insertBefore(errorMessage, loginForm.firstChild);
    }

    loginForm.addEventListener('submit', function(event) {
        const username = document.getElementById('username').value;
        const password = document.getElementById('password').value;

        errorMessage.style.display = 'none';
        errorMessage.innerText = '';

        if (username.trim() === '' || password.trim() === '') {
            event.preventDefault(); 
            errorMessage.innerText = 'Mohon maaf, Username dan Password tidak boleh kosong!';
            errorMessage.style.display = 'block'; 
        } 
        else if (password.length < 5) {
            event.preventDefault(); 
            errorMessage.innerText = 'Keamanan: Password harus terdiri dari minimal 5 karakter.';
            errorMessage.style.display = 'block';
        }
    });
});