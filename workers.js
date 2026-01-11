// Workers Page JavaScript with Razorpay Payment Integration
document.addEventListener('DOMContentLoaded', function() {
    console.log('%c👷 Workers Page Loaded with Payment Integration', 'color: #28a745; font-size: 14px; font-weight: bold;');
    
    // Check if Razorpay is loaded
    if (typeof Razorpay === 'undefined') {
        console.error('Razorpay SDK not loaded!');
        showNotification('Payment system not available. Please refresh the page.', 'error');
        return;
    }
    
    console.log('Razorpay Key ID:', window.razorpayConfig?.key_id);
    
    // Initialize event listeners for unlock buttons
    initializeUnlockButtons();
    
    // Check for previously paid workers (optional)
    checkPaymentStatusOnLoad();
});

// Initialize unlock button event listeners
function initializeUnlockButtons() {
    document.querySelectorAll('.unlock-btn:not([disabled])').forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            e.stopPropagation();
            
            const workerId = this.getAttribute('data-worker-id');
            const workerName = this.getAttribute('data-worker-name') || 'Worker';
            
            if (!workerId) {
                showNotification('Invalid worker ID', 'error');
                return;
            }
            
            console.log(`Initiating payment for Worker ID: ${workerId} - ${workerName}`);
            
            // Show processing indicator
            if (window.showPaymentProcessing) {
                window.showPaymentProcessing(workerId);
            }
            
            // Initiate payment
            initiatePayment(workerId, workerName);
        });
    });
    
    console.log(`Initialized ${document.querySelectorAll('.unlock-btn').length} unlock buttons`);
}

// Initiate Razorpay Payment
async function initiatePayment(workerId, workerName) {
    try {
        console.log(`Creating order for worker ${workerId}`);
        
        // 1. Create order on backend
        const orderResponse = await fetch('/api/create_order', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ worker_id: parseInt(workerId) })
        });
        
        const orderData = await orderResponse.json();
        
        if (!orderData.success) {
            throw new Error(orderData.error || 'Failed to create order');
        }
        
        console.log('Order created:', orderData.order_id);
        
        // 2. Configure Razorpay options
        const options = {
            key: window.razorpayConfig.key_id,
            amount: orderData.amount,
            currency: orderData.currency || 'INR',
            name: window.razorpayConfig.name || 'LocalWorkers Pune',
            description: `Unlock ${workerName}'s Contact`,
            order_id: orderData.order_id,
            handler: async function(response) {
                console.log('Payment successful:', response);
                await verifyPayment(response, workerId);
            },
            prefill: {
                name: window.razorpayConfig.prefill?.name || '',
                email: window.razorpayConfig.prefill?.email || '',
                contact: window.razorpayConfig.prefill?.contact || ''
            },
            theme: {
                color: window.razorpayConfig.theme?.color || '#28a745'
            },
            modal: {
                ondismiss: function() {
                    console.log('Payment modal dismissed');
                    if (window.handlePaymentError) {
                        window.handlePaymentError('Payment cancelled by user');
                    }
                }
            },
            notes: {
                worker_id: workerId,
                worker_name: workerName
            }
        };
        
        // 3. Open Razorpay checkout
        const rzp = new Razorpay(options);
        rzp.open();
        
        // Handle errors
        rzp.on('payment.failed', function(response) {
            console.error('Payment failed:', response.error);
            
            const errorMsg = response.error.description || 'Payment failed. Please try again.';
            
            if (window.handlePaymentError) {
                window.handlePaymentError(errorMsg);
            } else {
                showNotification(errorMsg, 'error');
            }
        });
        
    } catch (error) {
        console.error('Payment initiation error:', error);
        
        if (window.handlePaymentError) {
            window.handlePaymentError(error.message);
        } else {
            showNotification(`Payment error: ${error.message}`, 'error');
        }
    }
}

// Verify payment with backend
async function verifyPayment(paymentResponse, workerId) {
    try {
        console.log('Verifying payment:', paymentResponse);
        
        const verifyResponse = await fetch('/api/verify_payment', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                razorpay_payment_id: paymentResponse.razorpay_payment_id,
                razorpay_order_id: paymentResponse.razorpay_order_id,
                razorpay_signature: paymentResponse.razorpay_signature
            })
        });
        
        const verifyData = await verifyResponse.json();
        
        if (!verifyData.success) {
            throw new Error(verifyData.error || 'Payment verification failed');
        }
        
        console.log('Payment verified successfully for worker:', workerId);
        
        // Get the actual phone number from backend
        const phoneResponse = await fetch(`/api/check_payment/${workerId}`);
        const phoneData = await phoneResponse.json();
        
        if (phoneData.success && phoneData.phone) {
            // Update UI with unlocked phone
            if (window.handlePaymentSuccess) {
                window.handlePaymentSuccess(workerId, phoneData.phone);
            } else {
                updateWorkerUI(workerId, phoneData.phone);
            }
            
            // Show success notification
            showNotification('Payment successful! Contact details unlocked.', 'success');
            
            // Optional: Trigger analytics or tracking
            trackPaymentSuccess(workerId, paymentResponse.razorpay_payment_id);
            
        } else {
            throw new Error('Failed to get phone number after payment');
        }
        
    } catch (error) {
        console.error('Payment verification error:', error);
        
        if (window.handlePaymentError) {
            window.handlePaymentError(error.message);
        } else {
            showNotification(`Verification failed: ${error.message}`, 'error');
        }
    }
}

// Update worker UI after successful payment
function updateWorkerUI(workerId, phoneNumber) {
    try {
        // Update phone display
        const phoneElement = document.getElementById(`phone-${workerId}`);
        if (phoneElement) {
            phoneElement.innerHTML = `
                <span class="full-number">${phoneNumber}</span>
                <i class="fas fa-check-circle unlock-icon"></i>
            `;
            phoneElement.classList.remove('locked');
            phoneElement.classList.add('unlocked');
            
            // Make phone clickable to copy
            phoneElement.style.cursor = 'pointer';
            phoneElement.title = 'Click to copy phone number';
            
            phoneElement.addEventListener('click', function() {
                copyToClipboard(phoneNumber);
                showNotification('Phone number copied to clipboard!', 'success');
            });
        }
        
        // Update payment status badge
        const statusElement = document.getElementById(`payment-status-${workerId}`);
        if (statusElement) {
            statusElement.innerHTML = `
                <span class="status-badge paid">
                    <i class="fas fa-check-circle"></i> Unlocked
                </span>
            `;
        }
        
        // Replace unlock button with unlocked button
        const unlockBtn = document.getElementById(`unlock-btn-${workerId}`);
        if (unlockBtn) {
            unlockBtn.outerHTML = `
                <button class="unlocked-btn" disabled>
                    <i class="fas fa-check-circle"></i>
                    Contact Unlocked
                </button>
            `;
        }
        
        // Hide processing indicator
        const processingElement = document.getElementById(`processing-${workerId}`);
        if (processingElement) {
            processingElement.style.display = 'none';
        }
        
        console.log(`UI updated for worker ${workerId}`);
        
    } catch (error) {
        console.error('Error updating UI:', error);
    }
}

// Check payment status on page load (optional feature)
async function checkPaymentStatusOnLoad() {
    // This function can check payment status for all workers on page load
    // Useful if you want to verify status from backend
    
    // Example: Check first 5 workers
    const workerCards = document.querySelectorAll('.worker-card');
    const workerIds = Array.from(workerCards).map(card => 
        card.getAttribute('data-worker-id')
    ).filter(id => id);
    
    console.log(`Checking payment status for ${workerIds.length} workers...`);
    
    // You can implement batch checking or individual checks here
}

// Copy to clipboard utility
function copyToClipboard(text) {
    if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(text)
            .then(() => console.log('Copied to clipboard:', text))
            .catch(err => console.error('Clipboard error:', err));
    } else {
        // Fallback for older browsers
        const textArea = document.createElement('textarea');
        textArea.value = text;
        document.body.appendChild(textArea);
        textArea.select();
        document.execCommand('copy');
        document.body.removeChild(textArea);
        console.log('Copied to clipboard (fallback):', text);
    }
}

// Show notification (compatible with existing code)
function showNotification(message, type = 'info') {
    // Use existing notification system if available
    if (window.showToast) {
        const toastId = type === 'success' ? 'payment-success-toast' : 
                       type === 'error' ? 'payment-error-toast' : 'payment-processing-toast';
        window.showToast(toastId);
        return;
    }
    
    // Fallback notification
    console.log(`${type.toUpperCase()}: ${message}`);
    
    // Create simple notification
    const notification = document.createElement('div');
    notification.className = `simple-notification ${type}`;
    notification.innerHTML = `
        <i class="fas fa-${type === 'success' ? 'check-circle' : 'exclamation-circle'}"></i>
        <span>${message}</span>
    `;
    
    // Style the notification
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: ${type === 'success' ? '#d4edda' : '#f8d7da'};
        color: ${type === 'success' ? '#155724' : '#721c24'};
        padding: 12px 20px;
        border-radius: 5px;
        border: 1px solid ${type === 'success' ? '#c3e6cb' : '#f5c6cb'};
        display: flex;
        align-items: center;
        gap: 10px;
        z-index: 10000;
        animation: slideIn 0.3s ease;
    `;
    
    document.body.appendChild(notification);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => {
            document.body.removeChild(notification);
        }, 300);
    }, 5000);
    
    // Add animations if not present
    if (!document.querySelector('#notification-animations')) {
        const style = document.createElement('style');
        style.id = 'notification-animations';
        style.textContent = `
            @keyframes slideIn {
                from { transform: translateX(100%); opacity: 0; }
                to { transform: translateX(0); opacity: 1; }
            }
            @keyframes slideOut {
                from { transform: translateX(0); opacity: 1; }
                to { transform: translateX(100%); opacity: 0; }
            }
        `;
        document.head.appendChild(style);
    }
}

// Track payment success (optional for analytics)
function trackPaymentSuccess(workerId, paymentId) {
    // You can integrate with Google Analytics, Facebook Pixel, etc.
    console.log(`Payment tracked - Worker: ${workerId}, Payment: ${paymentId}`);
    
    // Example: Send to analytics endpoint
    // fetch('/api/track_payment', {
    //     method: 'POST',
    //     headers: {'Content-Type': 'application/json'},
    //     body: JSON.stringify({worker_id: workerId, payment_id: paymentId})
    // });
}

// Filter and Sort Functions (keep your existing code)
// ... [Your existing filter/sort functions remain unchanged] ...

// Make functions available globally for HTML inline scripts
window.initiatePayment = initiatePayment;
window.verifyPayment = verifyPayment;
window.updateWorkerUI = updateWorkerUI;
window.showNotification = showNotification;

// Console info
console.log('Razorpay payment integration ready!');
console.log('Make sure to:');
console.log('1. Update RAZORPAY_KEY_ID in app.py');
console.log('2. Test with Razorpay test credentials');
console.log('3. Check console for any errors');