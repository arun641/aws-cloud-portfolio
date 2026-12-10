# Git & GitHub Basics (Personal DevOps Notes)

A practical reference for using Git and GitHub over SSH in this portfolio.

---

## 1. How GitHub Authentication Works (SSH)

Instead of typing a password on every push, this machine authenticates to GitHub using an **SSH key** linked to `arun641`.

Test your connection anytime:
```bash
ssh -T git@github.com
# Expected: Hi arun641! You've successfully authenticated, but GitHub does not provide shell access.
```

> Always use the **SSH URL** (`git@github.com:arun641/<repo>.git`) for remotes, not `https://...`, so SSH keys are used automatically.

---

## 2. Starting a Repository (2 Ways)

### Way A: Push an Existing Local Folder to GitHub
Use this when you already created files locally:
```bash
git init -b main
git remote add origin git@github.com:arun641/<repo-name>.git
git add .
git commit -m "Initial commit"
git push -u origin main
```

### Way B: Clone an Existing GitHub Repo
Use this when the repository already exists on GitHub (or on a new machine):
```bash
git clone git@github.com:arun641/<repo-name>.git
cd <repo-name>
```

---

## 3. Git Identity (Personal vs. Office)

Set identity **locally** inside a repository (recommended when you have both personal and office accounts):
```bash
# Inside a personal repo
git config user.name "<your-personal-username>"
git config user.email "<your-personal-email>"

# Inside an office repo
git config user.name "<your-office-name>"
git config user.email "<your-office-email>"
```

Check your active config in the current folder:
```bash
git config --list
```

---

## 4. Daily Git Workflow

```bash
git status                  # See modified, staged, and untracked files
git diff                    # Review exact line changes before staging
git add <file>              # Stage a specific file
git add .                   # Stage all changes in the repo
git commit -m "Short note"  # Save a commit snapshot
git push                    # Upload commits to GitHub
```

Pull latest changes from GitHub:
```bash
git pull origin main
```

---

## 5. Branching (Best Practice for Projects)

Work on features or labs in a separate branch, then merge into `main`:
```bash
git checkout -b feature/iam-lab   # Create and switch to a new branch
git branch                        # List branches (* = current)
git push -u origin feature/iam-lab
```

Merge back to `main`:
```bash
git checkout main
git pull origin main
git merge feature/iam-lab
git push
```

---

## 6. Helpful Inspection & Undo Commands

```bash
git log --oneline -n 10              # View recent commit history
git restore <file>                   # Discard unstaged edits to a file
git restore --staged <file>          # Unstage a file (keeps your edits)
git commit --amend --no-edit         # Add staged changes to the last commit (before pushing)
```

> **Rule of thumb:** Never commit secrets (`.env`, `.pem`, `.key`, `*.tfvars`, `.aws/`). Keep them listed in `.gitignore`.
