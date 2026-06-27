import smtplib
from email.message import EmailMessage

EMAIL_ADDRESS = "baddalasaihanshitha@gmail.com"
EMAIL_PASSWORD = "utbt bxdk zyfg yrlf"

msg = EmailMessage()
msg["Subject"] = "Placement Reminder"
msg["From"] = EMAIL_ADDRESS
msg["To"] = "baddalasaihanshitha@gmail.com"

msg.set_content(
    "This is a test email from the Placement Management System."
)

with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
    smtp.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
    smtp.send_message(msg)

print("Email sent successfully!")