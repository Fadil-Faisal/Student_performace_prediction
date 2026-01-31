// Function to add the chatbot to the page
function loadChatbot() {
    // Create an iframe to hold the chatbot
    const iframe = document.createElement('iframe');
    iframe.src = '/chatbot_popup';
    iframe.style.position = 'fixed';
    iframe.style.bottom = '0';
    iframe.style.right = '0';
    iframe.style.width = '350px';
    iframe.style.height = '450px';
    iframe.style.border = 'none';
    iframe.style.zIndex = '1000';
    iframe.id = 'chatbot-iframe';
    
    // Add the iframe to the page
    document.body.appendChild(iframe);
    
    // Create a button to open the chatbot if it's not visible initially
    const chatButton = document.createElement('button');
    chatButton.innerHTML = `
        <svg xmlns="http://www.w3.org/2000/svg" class="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
        </svg>
    `;
    chatButton.style.position = 'fixed';
    chatButton.style.bottom = '20px';
    chatButton.style.right = '20px';
    chatButton.style.width = '50px';
    chatButton.style.height = '50px';
    chatButton.style.borderRadius = '50%';
    chatButton.style.backgroundColor = '#4B5563';
    chatButton.style.color = 'white';
    chatButton.style.border = 'none';
    chatButton.style.cursor = 'pointer';
    chatButton.style.zIndex = '999';
    chatButton.style.display = 'flex';
    chatButton.style.alignItems = 'center';
    chatButton.style.justifyContent = 'center';
    chatButton.id = 'chat-button';
    
    // Initial state - iframe hidden, button visible
    iframe.style.display = 'none';
    
    // Add click event to button
    chatButton.addEventListener('click', function() {
        iframe.style.display = 'block';
        chatButton.style.display = 'none';
    });
    
    // Add the button to the page
    document.body.appendChild(chatButton);
    
    // Listen for prediction results and send to chatbot
    document.addEventListener('predictionComplete', function(e) {
        const studentData = e.detail;
        
        // Send student data to the chatbot iframe
        const chatbotFrame = document.getElementById('chatbot-iframe');
        chatbotFrame.contentWindow.postMessage({
            type: 'studentData',
            data: studentData
        }, '*');
        
        // Show the chatbot if it's hidden
        iframe.style.display = 'block';
        chatButton.style.display = 'none';
    });
}

// Load the chatbot when the page is ready
document.addEventListener('DOMContentLoaded', loadChatbot);

// Function to dispatch prediction complete event
function notifyChatbotOfPrediction(predictionData) {
    // Create and dispatch a custom event with the prediction data
    const event = new CustomEvent('predictionComplete', { 
        detail: predictionData 
    });
    document.dispatchEvent(event);
}