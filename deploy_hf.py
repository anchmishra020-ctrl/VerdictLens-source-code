import os
from huggingface_hub import HfApi
from dotenv import load_dotenv

load_dotenv()

def deploy():
    token = os.environ.get("HF_TOKEN")
    if not token:
        print("Error: HF_TOKEN not found in environment variables.")
        return
        
    api = HfApi(token=token)

    try:
        user_info = api.whoami()
        username = user_info["name"]
        print(f"Logged in as: {username}")
    except Exception as e:
        print(f"Failed to authenticate: {e}")
        return

    repo_id = f"{username}/VerdictLens"

    print(f"Creating Space: {repo_id}...")
    api.create_repo(
        repo_id=repo_id,
        repo_type="space",
        space_sdk="docker",
        exist_ok=True
    )

    # Get API key from .env
    gemini_key = os.environ.get("GEMINI_API_KEY")
    if gemini_key:
        print("Adding GEMINI_API_KEY to Space secrets...")
        api.add_space_secret(
            repo_id=repo_id,
            key="GEMINI_API_KEY",
            value=gemini_key
        )
    else:
        print("Warning: GEMINI_API_KEY not found in .env")

    print("Uploading code to Hugging Face (this might take a minute)...")
    api.upload_folder(
        folder_path=".",
        repo_id=repo_id,
        repo_type="space",
        ignore_patterns=[
            ".git*", 
            "venv*", 
            ".venv*", 
            "__pycache__*", 
            "*.db", 
            "*.sqlite3", 
            "uploads/*", 
            "output/*", 
            "deploy_hf.py"
        ]
    )

    print(f"\n Deployed Successfully! ")
    print(f"Your app is building now at: https://huggingface.co/spaces/{repo_id}")

if __name__ == "__main__":
    deploy()
