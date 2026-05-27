import pyotp

secret = "T6SCRV45S4THADKKWKG3VOS4UKGKPTAT"
totp = pyotp.TOTP(secret)

print("SECRET:", secret)
print("CURRENT CODE:", totp.now())