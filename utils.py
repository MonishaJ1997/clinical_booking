from flask_mail import Mail, Message
from twilio.rest import Client
from config import Config

mail = Mail()

def send_email(app, subject, recipients, body):
    with app.app_context():
        msg = Message(subject, sender=Config.MAIL_USERNAME, recipients=recipients)
        msg.body = body
        mail.send(msg)
        print("✅ Email sent to", recipients)

def send_sms(to_number, message):
    try:
        client = Client(Config.TWILIO_SID, Config.TWILIO_AUTH_TOKEN)
        client.messages.create(body=message, from_=Config.TWILIO_NUMBER, to=to_number)
        print("✅ SMS sent to", to_number)
    except Exception as e:
        print("❌ SMS Error:", e)
