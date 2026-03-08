# GitHub Upload Guide - EVGG Project

## ⚠️ IMPORTANT: Git is not currently installed on this system

Since Git is not available, you have **two options**:

---

## Option 1: Install Git and Use Command Line (Recommended)

### Step 1: Install Git

Download and install Git for Windows:
- **URL**: https://git-scm.com/download/win
- **Installer**: Git-2.52.0-64-bit.exe
- During installation, accept all default options

After installation, **restart PowerShell** or VS Code terminal.

### Step 2: Initialize Repository

```powershell
cd "C:\transfer\Information Technology in Education\evgg"

# Initialize git
git init

# Set default branch to main
git branch -M main

# Configure user (replace with your details)
git config user.name "contact-shreyas"
git config user.email "your-email@example.com"

# Stage all files
git add .

# Create initial commit
git commit -m "chore: initial commit - EVGG governance platform"
```

### Step 3: Create GitHub Repository

```powershell
# Install GitHub CLI (optional but easier)
winget install --id GitHub.cli

# Or create repository manually:
# 1. Go to: https://github.com/new
# 2. Repository name: evgg
# 3. Description: Educational Vertical GenAI Governance Platform
# 4. Visibility: Private (recommended) or Public
# 5. DO NOT initialize with README (we have one)
# 6. Click "Create repository"
```

### Step 4: Push to GitHub

```powershell
# Add remote (replace with your repo URL)
git remote add origin https://github.com/contact-shreyas/evgg.git

# Push to GitHub
git push -u origin main
```

---

## Option 2: Use GitHub Desktop (Easier for Beginners)

### Step 1: Install GitHub Desktop

- **Download**: https://desktop.github.com/
- **Install** and sign in with your GitHub account (contact-shreyas)

### Step 2: Publish Repository

1. **Open GitHub Desktop**
2. Click: **File → Add Local Repository**
3. Browse to: `C:\transfer\Information Technology in Education\evgg`
4. If prompted "This directory does not appear to be a Git repository":
   - Click: **Create a repository**
   - Name: `evgg`
   - Description: `Educational Vertical GenAI Governance Platform`
   - ✅ Keep this code private (recommended)
   - Click: **Create Repository**
5. Review files to commit (should see ~50-100 files)
6. **Important**: Check that `.env` is NOT in the list (should be gitignored)
7. Commit message: `chore: initial commit - EVGG governance platform`
8. Click: **Publish repository**
9. Select account: **contact-shreyas**
10. ✅ Keep this code private
11. Click: **Publish Repository**

**Done!** Your repository is now at: `https://github.com/contact-shreyas/evgg`

---

## ✅ Pre-Upload Checklist (COMPLETED)

- ✅ **Secrets protected**: `.env` is gitignored, only `.env.example` with placeholders
- ✅ **Comprehensive .gitignore**: Covers Node, Python, Docker, OS files
- ✅ **README.md**: Complete setup, installation, and usage guide
- ✅ **Quality checks**: 15 backend tests passing, 4 frontend tests passing
- ✅ **Docker verified**: All 3 services running and healthy
- ✅ **Build artifacts excluded**: `node_modules/`, `.next/`, `__pycache__/`, etc.

## 📦 What Will Be Included

### Code (Safe to commit)
- ✅ `backend/` - Python FastAPI source code
- ✅ `frontend/` - Next.js React source code
- ✅ `docker-compose.yml` - Container orchestration
- ✅ `package.json`, `pyproject.toml` - Dependencies
- ✅ `.env.example` - Environment template (no secrets)
- ✅ `README.md` - Documentation
- ✅ `tests/` - Test suites
- ✅ All markdown documentation

### Files Excluded (Gitignored)
- ⛔ `.env` - Contains actual secrets
- ⛔ `node_modules/` - 434 npm packages (~200MB)
- ⛔ `.next/` - Build artifacts
- ⛔ `__pycache__/` - Python bytecode
- ⛔ `.venv/`, `venv/` - Virtual environments
- ⛔ `dist/`, `build/` - Build outputs
- ⛔ IDE files (.vscode/, .idea/)
- ⛔ Logs and temporary files

## 🔒 Security Verification

### Confirmed Safe
All secrets use placeholder values in `.env.example`:
```bash
DB_PASSWORD=change_this_password_in_production
OPENAI_API_KEY=sk-your-openai-key-here
JWT_SECRET=your-super-secret-jwt-key-change-me-in-production
```

### .env Status
- Actual `.env` file **exists** with real values
- ✅ `.env` is in `.gitignore` - **WILL NOT BE COMMITTED**
- ✅ Only `.env.example` will be committed

## 📝 Post-Upload Steps

Once repository is created:

1. **Verify .env is not committed**:
   ```powershell
   # Check GitHub repository - .env should NOT be visible
   # Only .env.example should appear
   ```

2. **Set up GitHub Actions (optional)**:
   - Add CI/CD workflow for automated testing
   - Docker image builds on push

3. **Configure branch protection**:
   - Require pull request reviews
   - Require status checks before merging

4. **Add collaborators** (if team project):
   - Settings → Collaborators → Add people

5. **Update repository settings**:
   - Add topics: `fastapi`, `nextjs`, `genai`, `education`, `docker`
   - Enable Discussions (optional)

## 🎉 Expected Result

Repository URL: `https://github.com/contact-shreyas/evgg`

**Repository Contents:**
```
contact-shreyas/evgg (Private)
├── backend/              # FastAPI backend
├── frontend/             # Next.js frontend
├── docker-compose.yml    # Container setup
├── .env.example          # Environment template
├── .gitignore           # 130+ ignore rules
├── README.md            # Complete documentation
└── ... (source files)

Total: ~100-150 files
Repository size: ~1-2 MB (without build artifacts)
```

## 🆘 Troubleshooting

### "Permission denied" when pushing
```powershell
# Use HTTPS with Personal Access Token
# GitHub → Settings → Developer settings → Personal access tokens
# Generate new token with 'repo' scope
# Use token as password when prompted
```

### ".env appears in commit"
```powershell
# Remove from staging
git rm --cached .env
git commit -m "fix: remove .env from version control"

# Verify .gitignore contains .env
cat .gitignore | Select-String ".env"
```

### "Large files detected"
```powershell
# Check file sizes
Get-ChildItem -Recurse | Where-Object {$_.Length -gt 50MB} | Select-Object FullName, Length

# Use Git LFS if needed
git lfs install
git lfs track "*.large-extension"
```

## 📞 Need Help?

- GitHub Docs: https://docs.github.com/en/get-started
- Git Tutorial: https://git-scm.com/book/en/v2
- VS Code Git Guide: https://code.visualstudio.com/docs/sourcecontrol/overview

---

**Current Status:** ✅ Project is ready to upload - just need Git installed!

**Next Action:** Choose Option 1 (Command Line) or Option 2 (GitHub Desktop) above.
