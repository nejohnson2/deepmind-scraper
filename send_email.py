#!/usr/bin/env python3
"""
Simple Email Sender
A single function to send emails using SMTP
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import os
from pathlib import Path

def send_email(
    to_email, 
    subject, 
    body, 
    from_email=None, 
    from_password=None,
    smtp_server=None,
    smtp_port=587,
    attachments=None,
    html_body=False
):
    """
    Send an email with optional attachments
    
    Args:
        to_email (str or list): Recipient email address(es)
        subject (str): Email subject
        body (str): Email body text
        from_email (str): Sender email address (optional, uses env var if not provided)
        from_password (str): Sender email password (optional, uses env var if not provided)
        smtp_server (str): SMTP server address (optional, auto-detects common providers)
        smtp_port (int): SMTP port (default: 587)
        attachments (list): List of file paths to attach (optional)
        html_body (bool): Whether body is HTML (default: False)
    
    Returns:
        bool: True if email sent successfully, False otherwise
    """
    
    try:
        # Get credentials from environment variables if not provided
        if not from_email:
            from_email = os.getenv('EMAIL_ADDRESS')
        if not from_password:
            from_password = os.getenv('EMAIL_PASSWORD')
        
        if not from_email or not from_password:
            print("Error: Email credentials not provided. Set EMAIL_ADDRESS and EMAIL_PASSWORD environment variables or pass them as parameters.")
            return False
        
        # Auto-detect SMTP server if not provided
        if not smtp_server:
            smtp_server = get_smtp_server(from_email)
        
        # Create message
        msg = MIMEMultipart()
        msg['From'] = from_email
        msg['Subject'] = subject
        
        # Handle multiple recipients
        if isinstance(to_email, list):
            msg['To'] = ', '.join(to_email)
            recipients = to_email
        else:
            msg['To'] = to_email
            recipients = [to_email]
        
        # Attach body
        if html_body:
            msg.attach(MIMEText(body, 'html'))
        else:
            msg.attach(MIMEText(body, 'plain'))
        
        # Add attachments if provided
        if attachments:
            for file_path in attachments:
                if os.path.isfile(file_path):
                    attach_file(msg, file_path)
                else:
                    print(f"Warning: Attachment not found: {file_path}")
        
        # Connect to server and send email
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()  # Enable security
        server.login(from_email, from_password)
        
        text = msg.as_string()
        server.sendmail(from_email, recipients, text)
        server.quit()
        
        print(f"Email sent successfully to {recipients}")
        return True
        
    except Exception as e:
        print(f"Error sending email: {e}")
        return False

def get_smtp_server(email):
    """Auto-detect SMTP server based on email domain"""
    domain = email.split('@')[1].lower()
    
    smtp_servers = {
        'gmail.com': 'smtp.gmail.com',
        'yahoo.com': 'smtp.mail.yahoo.com',
        'outlook.com': 'smtp-mail.outlook.com',
        'hotmail.com': 'smtp-mail.outlook.com',
        'live.com': 'smtp-mail.outlook.com',
        'aol.com': 'smtp.aol.com',
        'icloud.com': 'smtp.mail.me.com',
        'me.com': 'smtp.mail.me.com',
        'mac.com': 'smtp.mail.me.com'
    }
    
    return smtp_servers.get(domain, 'smtp.gmail.com')  # Default to Gmail

def attach_file(msg, file_path):
    """Attach a file to the email message"""
    try:
        with open(file_path, "rb") as attachment:
            part = MIMEBase('application', 'octet-stream')
            part.set_payload(attachment.read())
        
        encoders.encode_base64(part)
        part.add_header(
            'Content-Disposition',
            f'attachment; filename= {Path(file_path).name}'
        )
        msg.attach(part)
        
    except Exception as e:
        print(f"Error attaching file {file_path}: {e}")

# Example usage and testing
if __name__ == "__main__":
    # Example 1: Basic email
    success = send_email(
        to_email="nejohnson2@gmail.com",
        subject="Test Email",
        body="This is a test email sent from Python!",
        from_email="nejohnson2@gmail.com",
        from_password="ba2FBu8609Gk"
    )
    
    # Example 2: HTML email with multiple recipients
    # html_content = """
    # <html>
    #     <body>
    #         <h2>HTML Email Test</h2>
    #         <p>This is an <b>HTML</b> email with <i>formatting</i>.</p>
    #         <ul>
    #             <li>Point 1</li>
    #             <li>Point 2</li>
    #         </ul>
    #     </body>
    # </html>
    # """
    
    # success = send_email(
    #     to_email=["recipient1@example.com", "recipient2@example.com"],
    #     subject="HTML Email Test",
    #     body=html_content,
    #     html_body=True
    # )
    
    # Example 3: Email with attachments
    # success = send_email(
    #     to_email="recipient@example.com",
    #     subject="Email with Attachments",
    #     body="Please find the attached files.",
    #     attachments=["document.pdf", "image.jpg"]
    # )
    
    # Example 4: Using environment variables
    # Set these in your environment:
    # export EMAIL_ADDRESS="your_email@gmail.com"
    # export EMAIL_PASSWORD="your_password"
    
    # success = send_email(
    #     to_email="recipient@example.com",
    #     subject="Email using env vars",
    #     body="This email uses environment variables for credentials."
    # )
    
    print(f"Email operation completed: {'Success' if success else 'Failed'}")