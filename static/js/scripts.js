document.addEventListener('DOMContentLoaded', function() {
    const predictionForm = document.getElementById('prediction-form');
    const loadingSection = document.getElementById('loading');
    const resultsSection = document.getElementById('results');
    const errorSection = document.getElementById('error-message');
    const predictedGradeElement = document.getElementById('predicted-grade');
    const recommendationText = document.getElementById('recommendation-text');
    const factorsList = document.getElementById('factors-list');
    const gradeCircle = document.querySelector('.grade-circle');
    const themeToggleCheckbox = document.getElementById('theme-toggle-checkbox');
    const htmlElement = document.documentElement;
    
    // Theme initialization
    initializeTheme();
    
    // Theme toggle handler
    themeToggleCheckbox.addEventListener('change', function() {
        if (this.checked) {
            setTheme('dark');
        } else {
            setTheme('light');
        }
    });
    
    // Initialize theme based on saved preference or system preference
    function initializeTheme() {
        const savedTheme = localStorage.getItem('theme') || 'light';
        setTheme(savedTheme);
        themeToggleCheckbox.checked = savedTheme === 'dark';
    }
    
    // Set theme and save preference
    function setTheme(theme) {
        document.body.classList.add('theme-transition');
        htmlElement.setAttribute('data-theme', theme);
        localStorage.setItem('theme', theme);
        setTimeout(() => {
            document.body.classList.remove('theme-transition');
        }, 500);
    }
    
    // Form submission handler
    predictionForm.addEventListener('submit', function(event) {
        event.preventDefault();
        
        // Validate numeric inputs before submission
        validateNumericInputs();
        
        // Show loading state
        loadingSection.classList.remove('hidden');
        resultsSection.classList.add('hidden'); 
        errorSection.classList.add('hidden');
        
        // Collect form data
        const formData = new FormData(predictionForm);
        
        // Send prediction request
        fetch('/predict', {
            method: 'POST',
            body: formData
        })
        .then(response => {
            if (!response.ok) {
                throw new Error('Network response was not ok');
            }
            return response.json();
        })
        .then(data => {
            loadingSection.classList.add('hidden');
            resultsSection.classList.remove('hidden');
            
            predictedGradeElement.textContent = data.prediction;
            gradeCircle.className = 'grade-circle';
            gradeCircle.classList.add(`grade-${data.prediction.toLowerCase()}`);
            
            recommendationText.textContent = data.recommendation;
            factorsList.innerHTML = '';
            if (data.factors && data.factors.length > 0) {
                data.factors.forEach(factor => {
                    const li = document.createElement('li');
                    li.textContent = factor;
                    factorsList.appendChild(li);
                });
            } else {
                const li = document.createElement('li');
                li.textContent = 'No specific areas for improvement identified.';
                factorsList.appendChild(li);
            }
            
            document.getElementById('results-section').scrollIntoView({
                behavior: 'smooth'
            });
        })
        .catch(error => {
            console.error('Error:', error);
            loadingSection.classList.add('hidden');
            errorSection.classList.remove('hidden');
        });
    });
    
    // Reset button handler
    document.querySelector('.reset-btn').addEventListener('click', function() {
        resultsSection.classList.add('hidden');
        errorSection.classList.add('hidden');
    });
    
    // Form input validation for numeric inputs
    const numericInputs = document.querySelectorAll('input[type="number"]');
    numericInputs.forEach(input => {
        // Validate on blur (when input loses focus) instead of on every input
        input.addEventListener('blur', function() {
            const min = parseFloat(this.min);
            const max = parseFloat(this.max);
            let value = parseFloat(this.value);
            
            if (isNaN(value)) {
                this.value = min; // Default to minimum if invalid
            } else if (value < min) {
                this.value = min;
            } else if (value > max) {
                this.value = max;
            }
        });
        
        // Optional: Show feedback while typing
        input.addEventListener('input', function() {
            const min = parseFloat(this.min);
            const max = parseFloat(this.max);
            let value = parseFloat(this.value);
            
            if (!isNaN(value)) {
                if (value < min || value > max) {
                    this.style.borderColor = '#dc3545'; // Red border for out of range
                } else {
                    this.style.borderColor = ''; // Reset to default
                }
            }
        });
    });
    
    // Function to validate all numeric inputs before submission
    function validateNumericInputs() {
        numericInputs.forEach(input => {
            const min = parseFloat(input.min);
            const max = parseFloat(input.max);
            let value = parseFloat(input.value);
            
            if (isNaN(value)) {
                input.value = min;
            } else if (value < min) {
                input.value = min;
            } else if (value > max) {
                input.value = max;
            }
        });
    }
});