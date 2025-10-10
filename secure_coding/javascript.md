# JavaScript Secure Coding Guidelines

## Input Validation & XSS Prevention
- Always validate and sanitize user input on both client and server sides
- Use `textContent` instead of `innerHTML` when displaying user data
- Implement Content Security Policy (CSP) headers
- Use template engines with automatic escaping (e.g., React JSX, Vue templates)
- Avoid `eval()`, `Function()`, or insecure dynamic code execution
- Use `eslint` rules for style and safety

## Authentication & Authorization
- Store JWT tokens securely (httpOnly cookies for web apps)
- Implement proper token expiration and refresh mechanisms
- Use HTTPS for all authentication-related communications
- Implement proper CSRF protection
- Use secure session management practices

## API Security
- Validate all API inputs server-side
- Implement rate limiting and throttling
- Use proper HTTP methods and status codes
- Implement API versioning
- Use CORS appropriately (don't use wildcard `*` in production)

## Dependencies & Package Management
- Regularly audit npm dependencies for vulnerabilities
- Use `npm audit` and tools like Snyk
- Pin dependency versions in package-lock.json
- Avoid packages with known security issues
- Use `--production` flag in production deployments

## Cryptography & Secrets
- Never hard-code API keys or secrets in client-side code
- Use environment variables for server-side secrets
- Use crypto libraries like Web Crypto API or Node.js crypto module
- Implement proper random number generation
- Use HTTPS for all data transmission

## Error Handling & Logging
- Don't expose sensitive information in error messages
- Implement proper error boundaries (React) or error handling
- Use structured logging on server-side
- Sanitize error messages sent to clients
- Implement proper monitoring and alerting

## Node.js Specific Security
- Keep Node.js version updated
- Use helmet.js for security headers
- Implement request size limits
- Use secure HTTP headers
- Validate file uploads properly
- Use child_process safely with input validation

## Frontend Security (React/Vue/Angular)
- Implement proper component prop validation
- Use React's `dangerouslySetInnerHTML` carefully
- Validate form inputs before submission
- Implement proper routing guards
- Use secure build configurations

## Example Secure Code Patterns

### XSS Prevention
```javascript
// ✅ Good: Safe text content
const userMessage = document.createElement('p');
userMessage.textContent = userInput; // Automatically escaped
document.body.appendChild(userMessage);

// ❌ Bad: Potential XSS vulnerability
document.body.innerHTML = `<p>${userInput}</p>`;

// ✅ Good: Using DOMPurify for HTML sanitization
import DOMPurify from 'dompurify';
const cleanHTML = DOMPurify.sanitize(userHTML);
```

### Secure API Calls
```javascript
// ✅ Good: Proper error handling and validation
async function fetchUserData(userId) {
    try {
        if (!userId || typeof userId !== 'number') {
            throw new Error('Invalid user ID');
        }
        
        const response = await fetch(`/api/users/${encodeURIComponent(userId)}`, {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${getSecureToken()}`
            }
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        return await response.json();
    } catch (error) {
        console.error('Failed to fetch user data:', error.message);
        throw error;
    }
}
```

### Input Validation
```javascript
// ✅ Good: Comprehensive input validation
function validateEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email) && email.length <= 254;
}

function validateUserInput(userData) {
    const errors = [];
    
    if (!userData.name || userData.name.trim().length < 2) {
        errors.push('Name must be at least 2 characters');
    }
    
    if (!validateEmail(userData.email)) {
        errors.push('Invalid email format');
    }
    
    if (userData.age !== undefined && (userData.age < 0 || userData.age > 150)) {
        errors.push('Age must be between 0 and 150');
    }
    
    return {
        isValid: errors.length === 0,
        errors
    };
}
```

### Secure File Upload (Node.js)
```javascript
const multer = require('multer');
const path = require('path');

// ✅ Good: Secure file upload configuration
const upload = multer({
    dest: 'uploads/',
    limits: {
        fileSize: 5 * 1024 * 1024 // 5MB limit
    },
    fileFilter: (req, file, cb) => {
        const allowedTypes = /jpeg|jpg|png|pdf/;
        const extname = allowedTypes.test(path.extname(file.originalname).toLowerCase());
        const mimetype = allowedTypes.test(file.mimetype);
        
        if (mimetype && extname) {
            return cb(null, true);
        } else {
            cb(new Error('Invalid file type'));
        }
    }
});
```

## Security Headers (Express.js)
```javascript
const helmet = require('helmet');
const app = express();

// ✅ Good: Comprehensive security headers
app.use(helmet({
    contentSecurityPolicy: {
        directives: {
            defaultSrc: ["'self'"],
            styleSrc: ["'self'", "'unsafe-inline'"],
            scriptSrc: ["'self'"],
            imgSrc: ["'self'", "data:", "https:"]
        }
    },
    hsts: {
        maxAge: 31536000,
        includeSubDomains: true,
        preload: true
    }
}));
```
