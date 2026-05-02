"""
Secure Email Web App with Automated Encryption
================================================
A simple Flask application that demonstrates secure email communication
by automatically encrypting sensitive data before sending via SMTP,
and providing a decryption page to recover the original message.

Dependencies: Flask, pycryptodome
Install: pip install flask pycryptodome
"""

from flask import Flask, render_template, request, flash, redirect, url_for
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
import base64
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import re

app = Flask(__name__)
app.secret_key = 'flask-secret-key-for-session'

# ============================================================
# ENCRYPTION CONFIGURATION
# ============================================================
# Fixed AES key for demonstration purposes (16 bytes = AES-128).
# In production, use a securely generated and stored key.
AES_KEY = b'SecureKey12345!!'  # Exactly 16 bytes
# Fixed IV (Initialization Vector) for simplicity.
# In production, generate a random IV for each encryption.
AES_IV = b'InitVector12345!'   # Exactly 16 bytes

# ============================================================
# SMTP / GMAIL CONFIGURATION
# ============================================================
# Replace these with your Gmail credentials.
# You must enable "App Passwords" in your Google Account settings
# (Security > 2-Step Verification > App passwords).
SMTP_EMAIL = 'srinivasr.cse10@gmail.com'       # Your Gmail address
SMTP_PASSWORD = 'thva jnhd lzxc qzdu'        # Gmail App Password (NOT your regular password)

# ============================================================
# SENSITIVE KEYWORDS
# ============================================================
# If the message contains any of these keywords, it will be
# automatically encrypted before sending.
SENSITIVE_KEYWORDS = ['password', 'bank', 'confidential', 'secret', 'credit card', 'ssn']


def encrypt_message(plain_text):
    """
    Encrypts a plaintext message using AES (CBC mode).
    
    Process:
    1. Create an AES cipher object with the fixed key and IV.
    2. Pad the plaintext to a multiple of 16 bytes (AES block size).
    3. Encrypt the padded plaintext.
    4. Encode the ciphertext as base64 for safe text transmission.
    
    Returns: base64-encoded encrypted string
    """
    cipher = AES.new(AES_KEY, AES.MODE_CBC, AES_IV)
    # Pad the message to be a multiple of AES block size (16 bytes)
    padded_data = pad(plain_text.encode('utf-8'), AES.block_size)
    # Encrypt the padded data
    encrypted_bytes = cipher.encrypt(padded_data)
    # Encode to base64 so it can be safely sent as text in an email
    encrypted_base64 = base64.b64encode(encrypted_bytes).decode('utf-8')
    return encrypted_base64


def decrypt_message(encrypted_text):
    """
    Decrypts a base64-encoded AES-encrypted message.
    
    Process:
    1. Decode the base64 string back to bytes.
    2. Create an AES cipher object with the same key and IV used for encryption.
    3. Decrypt the ciphertext.
    4. Remove the padding to recover the original plaintext.
    
    Returns: original plaintext string
    """
    # Decode the base64 string to get encrypted bytes
    encrypted_bytes = base64.b64decode(encrypted_text)
    # Create cipher with the same key and IV
    cipher = AES.new(AES_KEY, AES.MODE_CBC, AES_IV)
    # Decrypt and remove padding
    decrypted_padded = cipher.decrypt(encrypted_bytes)
    decrypted_text = unpad(decrypted_padded, AES.block_size).decode('utf-8')
    return decrypted_text


def contains_sensitive_keywords(message):
    """
    Checks if the message contains any sensitive keywords.
    Uses case-insensitive matching.
    
    Returns: True if sensitive keywords found, False otherwise
    """
    message_lower = message.lower()
    for keyword in SENSITIVE_KEYWORDS:
        if keyword in message_lower:
            return True
    return False


def send_email(receiver_email, encrypted_message):
    """
    Sends an email containing the encrypted message via Gmail SMTP.
    
    Process:
    1. Create a MIME multipart email message.
    2. Set sender, receiver, and subject fields.
    3. Attach the encrypted message as the email body.
    4. Connect to Gmail's SMTP server (smtp.gmail.com:587).
    5. Start TLS encryption for the connection itself.
    6. Login with Gmail credentials.
    7. Send the email and close the connection.
    
    Note: You must use a Gmail App Password, not your regular password.
    Enable 2-Step Verification in Google Account, then generate an App Password.
    """
    msg = MIMEMultipart()
    msg['From'] = SMTP_EMAIL
    msg['To'] = receiver_email
    msg['Subject'] = 'Secure Encrypted Message'

    # The email body contains ONLY the encrypted text
    body = f"You have received an encrypted message:\n\n{encrypted_message}\n\nUse the Decrypt page to read this message."
    msg.attach(MIMEText(body, 'plain'))

    # Connect to Gmail SMTP server and send
    server = smtplib.SMTP('smtp.gmail.com', 587)
    server.starttls()  # Upgrade connection to TLS
    server.login(SMTP_EMAIL, SMTP_PASSWORD)
    server.send_message(msg)
    server.quit()


# ============================================================
# ROUTES
# ============================================================

@app.route('/')
def home():
    """Home page with project title and navigation."""
    return render_template('index.html')


@app.route('/send', methods=['GET', 'POST'])
def send():
    """
    Send Mail page.
    - GET: Display the form with receiver email and message fields.
    - POST: Process the form submission.
    
    Automation feature:
    If the message contains sensitive keywords (password, bank, confidential, etc.),
    it is automatically encrypted before sending. Otherwise, the user is notified
    that no sensitive content was detected (message is still encrypted for demo).
    """
    if request.method == 'POST':
        receiver_email = request.form.get('receiver_email', '').strip()
        message = request.form.get('message', '').strip()

        if not receiver_email or not message:
            flash('Please fill in all fields.', 'error')
            return render_template('send.html')

        # Check for sensitive keywords (automation feature)
        auto_detected = contains_sensitive_keywords(message)

        # Encrypt the message using AES
        encrypted = encrypt_message(message)

        if auto_detected:
            flash('⚠️ Sensitive keywords detected! Message was automatically encrypted.', 'warning')
        else:
            flash('Message encrypted for secure transmission.', 'info')

        # Attempt to send the encrypted email via SMTP
        try:
            send_email(receiver_email, encrypted)
            flash(f'✅ Encrypted email sent successfully to {receiver_email}!', 'success')
        except Exception as e:
            # If SMTP fails (e.g., credentials not configured), show the encrypted text
            flash(f'⚠️ Email sending failed ({str(e)}). Encrypted message shown below — you can copy and share it manually.', 'error')

        return render_template('send.html', encrypted_message=encrypted)

    return render_template('send.html')


@app.route('/decrypt', methods=['GET', 'POST'])
def decrypt():
    """
    Decrypt page.
    - GET: Display a textarea to paste encrypted text.
    - POST: Decrypt the pasted text and display the original message.
    """
    decrypted = None
    if request.method == 'POST':
        encrypted_text = request.form.get('encrypted_text', '').strip()
        if not encrypted_text:
            flash('Please paste the encrypted text.', 'error')
        else:
            try:
                # Decrypt the message using the same AES key and IV
                decrypted = decrypt_message(encrypted_text)
                flash('✅ Message decrypted successfully!', 'success')
            except Exception as e:
                flash(f'❌ Decryption failed: {str(e)}', 'error')

    return render_template('decrypt.html', decrypted_message=decrypted)


if __name__ == '__main__':
    # Run the Flask development server
    # Debug mode is ON for development; turn OFF in production
    app.run(debug=True, port=5000)
