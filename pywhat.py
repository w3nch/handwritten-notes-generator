import pywhatkit as pwk
from pywhatkit.core.exceptions import UnableToAccessApi

def generate_handwriting(text, output):
    try:
        pwk.text_to_handwriting(text, output, rgb=[0, 0, 255])
        print(f"[+] Handwritten image saved as {output}")
        return True
    except UnableToAccessApi:
        print("[-] pywhatkit API unreachable (expected issue)")
        return False

if __name__ == "__main__":
    txt = "Hello, this is a test message sent using pywhatkit!"
    success = generate_handwriting(txt, "demo.png")

    if not success:
        print("[!] Falling back will be added in phase 2")
