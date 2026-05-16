# GitHub Migration Downloader

A Python utility to securely generate and download full GitHub Migration archives (for importing to other platforms like GitLab, Bitbucket, or GitHub Enterprise), or simply download repository source code.

## Requirements

- Python 3.x
- `requests` package

## Installation

1. Create a virtual environment and activate it:
```bash
python3 -m venv venv
source venv/bin/activate
```

2. Install dependencies:
```bash
pip install requests
```

3. Copy the sample environment file and configure it:
```bash
cp .env.sample .env
```
Open `.env` and fill in your GitHub Personal Access Token (PAT), username, and repository name. Your PAT must have the `repo` scope to properly trigger and export migrations.

## Usage

If you have configured your `.env` file, simply run:
```bash
python migrate.py
```

Or you can override the target repository via command-line arguments:
```bash
python migrate.py octocat Hello-World
```

### Export Types

By default, the script generates a full **Migration Archive**. This archive contains your entire repository's history, `.git` directory, issues, pull requests, etc., which is the standard format required by most platform import tools.

If you only want a simple tarball of the source code (without git metadata or issues), you can specify `--type source`:
```bash
python migrate.py --type source
```
