import smtplib

def test_outlook():
    sender = "your_email@outlook.com"
    password = "your_outlook_password"
    
    try:
        server = smtplib.SMTP('smtp.office365.com', 587)
        server.starttls()
        server.login(sender, password)
        print("✅ Outlook login successful!")
        server.quit()
    except Exception as e:
        print(f"❌ Error: {e}")

test_outlook()