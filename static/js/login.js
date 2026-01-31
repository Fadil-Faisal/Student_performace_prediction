document.addEventListener('DOMContentLoaded', function() {
    const loginForm = document.getElementById('login-form');
    const loginError = document.getElementById('login-error');
    const loginBtn = document.querySelector('.login-btn');
    const btnText = document.querySelector('.btn-text');
    const btnLoader = document.querySelector('.btn-loader');
    
    // Function to show loading state
    function showLoading() {
        btnText.classList.add('hidden');
        btnLoader.classList.remove('hidden');
    }
    
    // Function to hide loading state
    function hideLoading() {
        btnText.classList.remove('hidden');
        btnLoader.classList.add('hidden');
    }
    
    // Form submission handler
    loginForm.addEventListener('submit', function(event) {
        event.preventDefault();
        
        // Show loading
        showLoading();
        
        // Get form data
        const formData = new FormData(loginForm);
        
        // Send login request
        fetch('/login', {
            method: 'POST',
            body: formData
        })
        .then(response => {
            if (!response.ok) {
                throw new Error('Login failed');
            }
            return response.json();
        })
        .then(data => {
            hideLoading();
            
            if (data.success) {
                // Redirect to dashboard on successful login
                window.location.href = data.redirect;
            } else {
                // Show error message
                loginError.classList.remove('hidden');
                setTimeout(() => {
                    loginError.classList.add('hidden');
                }, 3000);
            }
        })
        .catch(error => {
            console.error('Error:', error);
            hideLoading();
            loginError.classList.remove('hidden');
            setTimeout(() => {
                loginError.classList.add('hidden');
            }, 3000);
        });
    });
    
    // Add input animation effects
    const inputs = document.querySelectorAll('input');
    inputs.forEach(input => {
        input.addEventListener('focus', function() {
            this.parentElement.classList.add('focused');
        });
        
        input.addEventListener('blur', function() {
            if (this.value.length === 0) {
                this.parentElement.classList.remove('focused');
            }
        });
    });
});