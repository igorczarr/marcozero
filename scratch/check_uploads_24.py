import os

user_uploads_dir = r"C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.user_uploaded"
if os.path.exists(user_uploads_dir):
    files = [os.path.join(user_uploads_dir, f) for f in os.listdir(user_uploads_dir)]
    files.sort(key=lambda x: os.path.getmtime(x), reverse=True)
    print("Files in .user_uploaded (newest first):")
    for f in files[:5]:
        print(f"  {os.path.basename(f)} ({os.path.getsize(f)} bytes, mtime={os.path.getmtime(f)})")
