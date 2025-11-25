import os

# 1. Define your Groq API key here
api_key = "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"

# 2. Create the .streamlit folder if it doesn't exist
folder_path = ".streamlit"
if not os.path.exists(folder_path):
    os.makedirs(folder_path)
    print(f"✅ Created folder: {folder_path}")
else:
    print(f"ℹ️ Folder already exists: {folder_path}")

# 3. Create the secrets.toml file inside it
file_path = os.path.join(folder_path, "secrets.toml")
with open(file_path, "w") as f:
    f.write(f'GROQ_API_KEY = "{api_key}"')
    print(f"✅ Created file: {file_path}")

print("\n🎉 Success! You can now run 'streamlit run app.py'")
