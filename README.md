# 🔐 Secure Email Web App with Automated Encryption

A simple Flask web application that demonstrates secure email communication by automatically encrypting sensitive data before sending and providing decryption on the receiver side.

## Features

- **AES-128 Encryption** — Messages are encrypted using AES (CBC mode) before sending
- **Auto-Detection** — Keywords like "password", "bank", "confidential" trigger automatic encryption
- **Gmail SMTP** — Sends encrypted messages via Gmail
- **Decrypt Page** — Paste encrypted text to recover the original message

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Configure Gmail credentials in `app.py`:
   - Set `SMTP_EMAIL` to your Gmail address
   - Set `SMTP_PASSWORD` to a [Gmail App Password](https://support.google.com/accounts/answer/185833)
   - (Enable 2-Step Verification first, then generate an App Password)

3. Run the app:
   ```bash
   python app.py
   ```

4. Open http://localhost:5000 in your browser

## Project Structure

```
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── README.md
├── templates/
│   ├── index.html         # Home page
│   ├── send.html          # Send mail page
│   └── decrypt.html       # Decrypt page
└── static/
    └── style.css          # Stylesheet
```

## Notes

- The AES key is fixed for demonstration. In production, use secure key management.
- Gmail App Passwords are required (regular passwords won't work with SMTP).
- If email sending fails, the encrypted message is displayed for manual sharing.
