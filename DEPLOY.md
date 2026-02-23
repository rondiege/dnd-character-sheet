# Deploying to Streamlit Community Cloud

Free hosting for the character sheet generator. Your kid gets a bookmarkable URL.

## Step 1: Set Up Git (one-time)

If you don't have git configured on this machine yet:

```bash
# Install git (if not already installed)
xcode-select --install    # macOS — installs git along with dev tools

# Configure your identity
git config --global user.name "Your Name"
git config --global user.email "your-email@example.com"
```

## Step 2: Create a GitHub Account & Repo

1. Go to https://github.com and create an account (or sign in)
2. Click the **+** in the top right → **New repository**
3. Name it something like `dnd-character-sheet`
4. Set it to **Public** (Streamlit Cloud needs to read it; the app is free/non-commercial so this is fine)
5. Do NOT check "Add a README" (we already have one)
6. Click **Create repository**
7. GitHub will show you a page with setup commands — keep that page open

## Step 3: Set Up GitHub Authentication

You need a way for git on your machine to push to GitHub. Easiest option:

### Option A: GitHub CLI (recommended)

```bash
# Install
brew install gh

# Login — opens a browser to authenticate
gh auth login
```

Follow the prompts: GitHub.com → HTTPS → Login with browser.

### Option B: SSH Key

```bash
# Generate a key (hit enter through all prompts)
ssh-keygen -t ed25519 -C "your-email@example.com"

# Copy the public key
cat ~/.ssh/id_ed25519.pub | pbcopy

# Add it to GitHub:
# Go to https://github.com/settings/keys → New SSH key → paste → Save
```

## Step 4: Push the Project

From the project directory:

```bash
cd /Users/rachelleondiege/project/DnD

# Initialize git repo
git init

# Create a .gitignore
cat > .gitignore << 'EOF'
.venv/
__pycache__/
*.pyc
.idea/
.DS_Store
EOF

# Stage all files
git add .

# Commit
git commit -m "Initial commit: D&D character sheet generator"

# Connect to your GitHub repo (replace with YOUR repo URL from Step 2)
git remote add origin https://github.com/YOUR_USERNAME/dnd-character-sheet.git

# Push
git branch -M main
git push -u origin main
```

## Step 5: Deploy on Streamlit Community Cloud

1. Go to https://share.streamlit.io
2. Click **Sign in with GitHub**
3. Click **New app**
4. Select your repo (`dnd-character-sheet`), branch (`main`), and main file (`app.py`)
5. Click **Deploy**

It takes about 1-2 minutes. You'll get a URL like:

```
https://your-username-dnd-character-sheet-app-xxxxx.streamlit.app
```

Bookmark it, share it with your kid — done!

## Updating the App

After making changes locally:

```bash
cd /Users/rachelleondiege/project/DnD
git add .
git commit -m "Description of what changed"
git push
```

Streamlit Cloud auto-redeploys within a minute.

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `git push` asks for password | Use `gh auth login` (Step 3A) or set up SSH (Step 3B) |
| Streamlit deploy fails | Check that `requirements.txt` is in the repo root |
| App crashes on Streamlit Cloud | Check the logs in the Streamlit Cloud dashboard (bottom-right menu on your app) |
| "No module named X" | Make sure the package is in `requirements.txt` and push again |