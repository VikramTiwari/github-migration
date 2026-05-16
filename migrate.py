import sys
import os
import time
import requests
import argparse

def load_env_file():
    if os.path.exists(".env"):
        with open(".env") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    if "=" in line:
                        key, val = line.split("=", 1)
                        os.environ[key.strip()] = val.strip()

def export_migration(username, repo, pat):
    headers = {
        "Accept": "application/vnd.github.v3+json",
        "Authorization": f"token {pat}"
    }

    full_repo_name = f"{username}/{repo}"
    print(f"Starting GitHub migration export for {full_repo_name}...")
    
    start_url = "https://api.github.com/user/migrations"
    payload = {
        "repositories": [full_repo_name],
        "lock_repositories": False
    }
    
    resp = requests.post(start_url, headers=headers, json=payload)
    if resp.status_code != 201:
        print(f"Failed to start migration: HTTP {resp.status_code}")
        print(resp.text)
        print("\nNote: If the repository belongs to an organization rather than your user account,")
        print("you may need to use the organization migration API instead.")
        sys.exit(1)
        
    migration_id = resp.json()["id"]
    print(f"Migration started successfully. Migration ID: {migration_id}")
    
    status_url = f"https://api.github.com/user/migrations/{migration_id}"
    print("Waiting for migration to finish exporting... this may take a few minutes.")
    
    while True:
        status_resp = requests.get(status_url, headers=headers)
        if status_resp.status_code != 200:
            print(f"\nError checking migration status: HTTP {status_resp.status_code}")
            print(status_resp.text)
            sys.exit(1)
            
        state = status_resp.json()["state"]
        
        if state == "exported":
            print("\nMigration export complete!")
            break
        elif state == "failed":
            print("\nMigration failed on GitHub's end.")
            sys.exit(1)
        else:
            sys.stdout.write(".")
            sys.stdout.flush()
            time.sleep(5)
            
    print("Downloading the migration archive...")
    archive_url = f"https://api.github.com/user/migrations/{migration_id}/archive"
    archive_resp = requests.get(archive_url, headers=headers, stream=True)
    
    if archive_resp.status_code == 200:
        filename = f"{repo}-migration.tar.gz"
        with open(filename, 'wb') as f:
            for chunk in archive_resp.iter_content(chunk_size=8192):
                f.write(chunk)
        print(f"✅ Success! Migration archive downloaded to {os.path.abspath(filename)}")
    else:
        print(f"Failed to download archive: HTTP {archive_resp.status_code}")
        print(archive_resp.text)

def download_source(username, repo, pat):
    headers = {
        "Accept": "application/vnd.github.v3+json",
        "Authorization": f"token {pat}"
    }

    print(f"Fetching repository details for {username}/{repo}...")
    repo_api_url = f"https://api.github.com/repos/{username}/{repo}"
    
    repo_resp = requests.get(repo_api_url, headers=headers)
    if repo_resp.status_code != 200:
        print(f"Error fetching repository: HTTP {repo_resp.status_code}")
        try:
            print(repo_resp.json().get('message', ''))
        except:
            pass
        sys.exit(1)
        
    default_branch = repo_resp.json().get("default_branch", "main")
    archive_api_url = f"https://api.github.com/repos/{username}/{repo}/tarball/{default_branch}"
    
    filename = f"{repo}-source.tar.gz"
    print(f"Downloading '{default_branch}' branch source to {filename}...")
    
    archive_resp = requests.get(archive_api_url, headers=headers, stream=True)
    
    if archive_resp.status_code == 200:
        with open(filename, 'wb') as f:
            for chunk in archive_resp.iter_content(chunk_size=8192):
                f.write(chunk)
        print(f"\n✅ Success! Downloaded source code to {os.path.abspath(filename)}")
    else:
        print(f"Failed to download source: HTTP {archive_resp.status_code}")
        print(archive_resp.text)

if __name__ == "__main__":
    load_env_file()
    
    parser = argparse.ArgumentParser(description="Download a GitHub repository or export a migration archive.")
    parser.add_argument("--type", choices=["migration", "source"], default="migration",
                        help="Type of export: 'migration' (full GitHub export) or 'source' (just the code tarball). Default is 'migration'.")
    parser.add_argument("username", nargs="?", default=os.environ.get("GITHUB_USERNAME"),
                        help="GitHub username. Falls back to GITHUB_USERNAME in .env")
    parser.add_argument("repo", nargs="?", default=os.environ.get("GITHUB_REPO"),
                        help="GitHub repository name. Falls back to GITHUB_REPO in .env")
    
    args = parser.parse_args()
    
    if not args.username or not args.repo:
        parser.print_help()
        print("\nError: Please provide username and repo either via arguments or .env file.")
        sys.exit(1)
        
    pat = os.environ.get("GITHUB_PAT")
    if not pat or "YOUR_PAT" in pat:
        print("Error: A valid GitHub PAT is required. Please set GITHUB_PAT in your .env file.")
        sys.exit(1)
        
    if args.type == "migration":
        export_migration(args.username, args.repo, pat)
    else:
        download_source(args.username, args.repo, pat)
