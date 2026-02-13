document.addEventListener('DOMContentLoaded', function() {
    // API Configuration
    const API_BASE_URL = 'http://localhost:5000/api';
    
    // Custom Cursor (guarded)
    const customCursor = document.getElementById('customCursor');
    const cursorDot = document.getElementById('cursorDot');
    
    if (customCursor && cursorDot) {
        document.addEventListener('mousemove', (e) => {
            customCursor.style.left = e.clientX + 'px';
            customCursor.style.top = e.clientY + 'px';
            
            cursorDot.style.left = e.clientX + 'px';
            cursorDot.style.top = e.clientY + 'px';
        });
    }
    
    // Interactive elements cursor effect
    const interactiveElements = document.querySelectorAll('button, input, .features-list li, .floating-element');
    
    interactiveElements.forEach(el => {
        el.addEventListener('mouseenter', () => {
            if (customCursor) {
                customCursor.style.transform = 'scale(1.5)';
                customCursor.style.borderColor = 'rgba(255, 255, 255, 0.7)';
            }
            if (cursorDot) {
                cursorDot.style.transform = 'scale(1.5)';
                cursorDot.style.background = '#fff';
            }
        });
        
        el.addEventListener('mouseleave', () => {
            if (customCursor) {
                customCursor.style.transform = 'scale(1)';
                customCursor.style.borderColor = 'rgba(255, 255, 255, 0.3)';
            }
            if (cursorDot) {
                cursorDot.style.transform = 'scale(1)';
                cursorDot.style.background = '#fff';
            }
        });
    });
    
    // Create background particles (guarded)
    const bgParticles = document.getElementById('bgParticles');
    if (bgParticles) {
        for (let i = 0; i < 60; i++) {
            const particle = document.createElement('div');
            particle.classList.add('particle');
            
            // Random position and size
            const size = Math.random() * 3 + 1;
            const left = Math.random() * 100;
            const animationDuration = Math.random() * 20 + 10;
            const animationDelay = Math.random() * 20;
            
            particle.style.width = `${size}px`;
            particle.style.height = `${size}px`;
            particle.style.left = `${left}%`;
            particle.style.animationDuration = `${animationDuration}s`;
            particle.style.animationDelay = `${animationDelay}s`;
            
            bgParticles.appendChild(particle);
        }
    }
    
    // Form Toggle (guarded)
    const loginToggle = document.getElementById('loginToggle');
    const signupToggle = document.getElementById('signupToggle');
    const loginForm = document.getElementById('loginForm');
    const signupForm = document.getElementById('signupForm');
    
    if (loginToggle && signupToggle && loginForm && signupForm) {
        loginToggle.addEventListener('click', () => {
            loginToggle.classList.add('active');
            signupToggle.classList.remove('active');
            loginForm.classList.add('active');
            signupForm.classList.remove('active');
        });
        
        signupToggle.addEventListener('click', () => {
            signupToggle.classList.add('active');
            loginToggle.classList.remove('active');
            signupForm.classList.add('active');
            loginForm.classList.remove('active');
        });
    }
    
    // Generate day options for DOB (guarded)
    const dobDay = document.getElementById('dobDay');
    if (dobDay) {
        for (let i = 1; i <= 31; i++) {
            const option = document.createElement('option');
            option.value = i;
            option.textContent = i;
            dobDay.appendChild(option);
        }
    }
    
    // Generate year options for DOB (from 1950 to current year - 18) (guarded)
    const dobYear = document.getElementById('dobYear');
    const currentYear = new Date().getFullYear();
    const minYear = currentYear - 100;
    const maxYear = currentYear - 18;
    
    if (dobYear) {
        for (let i = maxYear; i >= minYear; i--) {
            const option = document.createElement('option');
            option.value = i;
            option.textContent = i;
            dobYear.appendChild(option);
        }
    }
    
    // OTP Input Navigation
    const otpInputs = document.querySelectorAll('.otp-input');
    otpInputs.forEach((input, index) => {
        input.addEventListener('input', (e) => {
            // Auto-focus next input
            if (e.target.value.length === 1 && index < otpInputs.length - 1) {
                otpInputs[index + 1].focus();
            }
            
            // Auto-verify when all inputs are filled
            const allFilled = Array.from(otpInputs).every(input => input.value.length === 1);
            if (allFilled) {
                verifyOtp();
            }
        });
        
        input.addEventListener('keydown', (e) => {
            // Move to previous input on backspace
            if (e.key === 'Backspace' && input.value.length === 0 && index > 0) {
                otpInputs[index - 1].focus();
            }
        });
    });
    
    // Form Submission Handlers
    const loginFormElement = document.getElementById('loginForm');
    const signupFormElement = document.getElementById('signupForm');
    
    // SIGNUP FORM HANDLER
    if (signupFormElement) {
        signupFormElement.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const firstName = document.getElementById('firstName').value;
            const lastName = document.getElementById('lastName').value;
            const dobDay = document.getElementById('dobDay').value;
            const dobMonth = document.getElementById('dobMonth').value;
            const dobYear = document.getElementById('dobYear').value;
            const email = document.getElementById('signupEmail').value;
            const password = document.getElementById('signupPassword').value;
            
            // Validate
            if (!firstName || !lastName || !dobDay || !dobMonth || !dobYear || !email || !password) {
                showMessage('signupMessage', 'Please fill in all fields', 'error');
                return;
            }
            
            if (password.length < 8) {
                showMessage('signupMessage', 'Password must be at least 8 characters', 'error');
                return;
            }
            
            // Show loading
            const signupBtnText = document.getElementById('signupBtnText');
            const signupSpinner = document.getElementById('signupSpinner');
            signupBtnText.textContent = 'Creating Account...';
            signupSpinner.style.display = 'inline-block';
            
            try {
                const response = await fetch(`${API_BASE_URL}/auth/signup`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        firstName,
                        lastName,
                        dobDay,
                        dobMonth,
                        dobYear,
                        email,
                        password
                    })
                });
                
                const data = await response.json();
                
                if (response.ok) {
                    // Store token and email
                    localStorage.setItem('auth_token', data.token);
                    localStorage.setItem('user_email', email);
                    
                    // Show OTP section
                    document.getElementById('otpSection').classList.add('active');
                    showMessage('signupMessage', data.message, 'success');
                } else {
                    showMessage('signupMessage', data.error || 'Signup failed', 'error');
                }
            } catch (error) {
                showMessage('signupMessage', 'Network error. Please try again.', 'error');
                console.error('Signup error:', error);
            } finally {
                signupBtnText.textContent = 'Create Account';
                signupSpinner.style.display = 'none';
            }
        });
    }
    
    // LOGIN FORM HANDLER
    if (loginFormElement) {
        loginFormElement.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const email = document.getElementById('loginEmail').value;
            const password = document.getElementById('loginPassword').value;
            
            if (!email || !password) {
                showMessage('loginMessage', 'Please fill in all fields', 'error');
                return;
            }
            
            const loginBtnText = document.getElementById('loginBtnText');
            const loginSpinner = document.getElementById('loginSpinner');
            loginBtnText.textContent = 'Signing In...';
            loginSpinner.style.display = 'inline-block';
            
            try {
                const response = await fetch(`${API_BASE_URL}/auth/login`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ email, password })
                });
                
                const data = await response.json();
                
                if (response.ok) {
                    localStorage.setItem('auth_token', data.token);
                    localStorage.setItem('user', JSON.stringify(data.user));
                    showMessage('loginMessage', data.message, 'success');
                    
                    setTimeout(() => {
                        window.location.href = '/dashboard.html';
                    }, 1500);
                } else {
                    showMessage('loginMessage', data.error || 'Login failed', 'error');
                }
            } catch (error) {
                showMessage('loginMessage', 'Network error. Please try again.', 'error');
                console.error('Login error:', error);
            } finally {
                loginBtnText.textContent = 'Sign In';
                loginSpinner.style.display = 'none';
            }
        });
    }
    
    // OTP Verification Button
    const verifyOtpBtn = document.getElementById('verifyOtpBtn');
    if (verifyOtpBtn) verifyOtpBtn.addEventListener('click', verifyOtp);
    
    // Resend OTP Button
    const resendOtpBtn = document.getElementById('resendOtpBtn');
    if (resendOtpBtn) {
        resendOtpBtn.addEventListener('click', async () => {
            const email = localStorage.getItem('user_email') || document.getElementById('signupEmail').value;
            
            if (!email) {
                showMessage('signupMessage', 'Email not found', 'error');
                return;
            }
            
            try {
                const response = await fetch(`${API_BASE_URL}/auth/resend-otp`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ email })
                });
                
                const data = await response.json();
                
                if (response.ok) {
                    showMessage('signupMessage', 'New OTP sent to your email', 'success');
                    
                    // Clear OTP inputs
                    otpInputs.forEach(input => input.value = '');
                    if (otpInputs[0]) otpInputs[0].focus();
                } else {
                    showMessage('signupMessage', data.error || 'Failed to resend OTP', 'error');
                }
            } catch (error) {
                showMessage('signupMessage', 'Network error. Please try again.', 'error');
            }
        });
    }
    
    // Google Login/Signup Buttons
    const googleLoginBtn = document.getElementById('googleLoginBtn');
    const googleSignupBtn = document.getElementById('googleSignupBtn');
    
    if (googleLoginBtn) {
        googleLoginBtn.addEventListener('click', (e) => handleGoogleAuth(e, 'login'));
    }
    
    if (googleSignupBtn) {
        googleSignupBtn.addEventListener('click', (e) => handleGoogleAuth(e, 'signup'));
    }
    
    // Helper function to show messages
    function showMessage(elementId, message, type) {
        const element = document.getElementById(elementId);
        if (!element) return;
        
        element.textContent = message;
        element.className = 'message';
        element.classList.add(type === 'success' ? 'success-message' : 'error-message');
        element.style.display = 'block';
        
        // Auto-hide after 5 seconds
        setTimeout(() => {
            element.style.display = 'none';
        }, 5000);
    }
    
    // Floating elements interaction
    const floatingElements = document.querySelectorAll('.floating-element');
    floatingElements.forEach(el => {
        el.addEventListener('mouseenter', () => {
            el.style.transform = 'scale(1.2)';
            el.style.background = 'rgba(255, 255, 255, 0.1)';
            el.style.boxShadow = '0 0 30px rgba(255, 255, 255, 0.3)';
        });
        
        el.addEventListener('mouseleave', () => {
            el.style.transform = 'scale(1)';
            el.style.background = 'rgba(255, 255, 255, 0.03)';
            el.style.boxShadow = 'none';
        });
    });
    
    // Interactive background particles
    document.addEventListener('mousemove', (e) => {
        const particles = document.querySelectorAll('.particle');
        const mouseX = e.clientX / window.innerWidth;
        const mouseY = e.clientY / window.innerHeight;
        
        particles.forEach(particle => {
            const speed = parseFloat(particle.style.animationDuration);
            if (!isNaN(speed)) {
                const newSpeed = speed + (mouseX * 5) - 2.5;
                particle.style.animationDuration = `${Math.max(8, Math.min(25, newSpeed))}s`;
            }
        });
    });
    
    // Check if user is already logged in
    function checkAuthStatus() {
        const token = localStorage.getItem('auth_token');
        const user = localStorage.getItem('user');
        const currentPath = window.location.pathname;
        
        // If on login page and already authenticated, redirect to dashboard
        if (token && user && (currentPath === '/' || currentPath === '/index.html')) {
            window.location.href = '/dashboard.html';
        }
    }
    
    checkAuthStatus();
});

// OTP Verification Function (defined globally)
async function verifyOtp() {
    const otpInputs = document.querySelectorAll('.otp-input');
    const otpValues = Array.from(otpInputs).map(input => input.value);
    const otp = otpValues.join('');
    const email = localStorage.getItem('user_email') || document.getElementById('signupEmail').value;
    const API_BASE_URL = 'http://localhost:5000/api';
    
    if (otp.length !== 6) {
        showMessage('signupMessage', 'Please enter the complete 6-digit OTP', 'error');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/auth/verify-otp`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ email, otp })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showMessage('signupMessage', data.message, 'success');
            
            setTimeout(() => {
                alert('Email verified successfully! You can now log in.');
                
                // Switch to login form
                const loginToggle = document.getElementById('loginToggle');
                if (loginToggle) loginToggle.click();
                
                // Reset signup form
                const signupForm = document.getElementById('signupForm');
                if (signupForm) signupForm.reset();
                
                // Hide OTP section
                const otpSection = document.getElementById('otpSection');
                if (otpSection) otpSection.classList.remove('active');
                
                // Clear OTP inputs
                otpInputs.forEach(input => input.value = '');
                
                // Clear stored email
                localStorage.removeItem('user_email');
            }, 2000);
        } else {
            showMessage('signupMessage', data.error || 'Verification failed', 'error');
        }
    } catch (error) {
        showMessage('signupMessage', 'Network error. Please try again.', 'error');
        console.error('OTP verification error:', error);
    }
}

// Google Authentication Handler
async function handleGoogleAuth(event, type) {
    event.preventDefault();
    
    const button = event.currentTarget;
    const googleText = button.querySelector('span');
    const googleSpinner = button.querySelector('.loading-spinner');
    const isLogin = type === 'login';
    const API_BASE_URL = 'http://localhost:5000/api';
    
    // Store reference to button for later use
    const currentButton = button;
    
    if (googleText) googleText.textContent = 'Connecting to Google...';
    if (googleSpinner) googleSpinner.style.display = 'inline-block';
    currentButton.disabled = true;
    
    try {
        // Replace with your actual Google Client ID
        const clientId = '99441489500-hs4m1lgpvflakqdh1r7hlidr5mrluhvb.apps.googleusercontent.com'; // Get this from Google Cloud Console
        
        // Load Google Identity Services script
        await loadGoogleScript();
        
        // Initialize Google OAuth
        const client = google.accounts.oauth2.initCodeClient({
            client_id: clientId,
            scope: 'email profile openid',
            ux_mode: 'popup',
            callback: async (response) => {
                if (response.code) {
                    try {
                        const authResponse = await fetch(`${API_BASE_URL}/auth/google`, {
                            method: 'POST',
                            headers: {
                                'Content-Type': 'application/json'
                            },
                            body: JSON.stringify({ 
                                credential: response.code,
                                type: type 
                            })
                        });
                        
                        const data = await authResponse.json();
                        
                        if (authResponse.ok) {
                            localStorage.setItem('auth_token', data.token);
                            localStorage.setItem('user', JSON.stringify(data.user));
                            
                            const messageElement = isLogin ? 'loginMessage' : 'signupMessage';
                            showMessage(messageElement, data.message, 'success');
                            
                            setTimeout(() => {
                                window.location.href = '/dashboard.html';
                            }, 1500);
                        } else {
                            console.error('Auth error:', data.error);
                            const messageElement = isLogin ? 'loginMessage' : 'signupMessage';
                            showMessage(messageElement, data.error || 'Authentication failed', 'error');
                        }
                    } catch (error) {
                        console.error('Error during authentication:', error);
                        const messageElement = isLogin ? 'loginMessage' : 'signupMessage';
                        showMessage(messageElement, 'Authentication failed. Please try again.', 'error');
                    }
                }
            },
            error_callback: (error) => {
                console.error('Google OAuth error:', error);
                const messageElement = isLogin ? 'loginMessage' : 'signupMessage';
                showMessage(messageElement, 'Google authentication cancelled', 'error');
            }
        });
        
        client.requestCode();
        
    } catch (error) {
        console.error('Google Auth error:', error);
        const messageElement = isLogin ? 'loginMessage' : 'signupMessage';
        showMessage(messageElement, 'Failed to initialize Google authentication', 'error');
    } finally {
        if (googleText) googleText.textContent = isLogin ? 'Sign in with Google' : 'Sign up with Google';
        if (googleSpinner) googleSpinner.style.display = 'none';
        currentButton.disabled = false;
    }
}

// Load Google Script
function loadGoogleScript() {
    return new Promise((resolve, reject) => {
        if (document.querySelector('script[src*="accounts.google.com/gsi/client"]')) {
            resolve();
            return;
        }
        
        const script = document.createElement('script');
        script.src = 'https://accounts.google.com/gsi/client';
        script.async = true;
        script.defer = true;
        script.onload = resolve;
        script.onerror = reject;
        document.head.appendChild(script);
    });
}

// Global showMessage function for OTP verification
function showMessage(elementId, message, type) {
    const element = document.getElementById(elementId);
    if (!element) return;
    
    element.textContent = message;
    element.className = 'message';
    element.classList.add(type === 'success' ? 'success-message' : 'error-message');
    element.style.display = 'block';
    
    setTimeout(() => {
        element.style.display = 'none';
    }, 5000);
}