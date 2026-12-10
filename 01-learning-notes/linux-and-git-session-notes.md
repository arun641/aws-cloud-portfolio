# Linux, Git & AWS CLI Setup Commands (Session Notes)

A reference of every Linux, Git, and AWS CLI command used to set up this workspace, connect GitHub over SSH, install AWS CLI v2 without `sudo`, and verify AWS access.

---

## 1. Linux Commands Used

| Command | Purpose |
|---|---|
| `ls -la ~/Documents` | List all files and hidden directories (`-a`) in long format (`-l`). |
| `mkdir -p dir1 dir2 dir3` | Create directories (and any missing parent directories) without failing if they already exist. |
| `which aws terraform gh` | Check whether commands are installed and print their executable paths. |
| `echo "$PATH"` | Display the directories your shell searches for commands. |
| `uname -m` | Check system architecture (e.g., `x86_64`) before downloading software. |
| `sudo -n true` | Test whether `sudo` works without prompting for a password. |
| `curl -fsSL "<url>" -o file.zip` | Download a file (`-f` fail on HTTP error, `-sS` silent except errors, `-L` follow redirects). |
| `unzip -q file.zip -d /tmp/dir` | Extract a zip archive quietly (`-q`) into a specific directory (`-d`). |
| `rm -rf /tmp/dir` | Remove temporary installation files after setup completes. |

### User-Space AWS CLI v2 Install (No `sudo` Needed)
Because `~/.local/bin` is already in `$PATH`, AWS CLI v2 was installed locally for the current user:
```bash
mkdir -p /tmp/awscli-install
curl -fsSL "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o /tmp/awscli-install/awscliv2.zip
unzip -q /tmp/awscli-install/awscliv2.zip -d /tmp/awscli-install
/tmp/awscli-install/aws/install --install-dir "$HOME/.local/aws-cli" --bin-dir "$HOME/.local/bin"
rm -rf /tmp/awscli-install
aws --version
```

---

## 2. Git & SSH Commands Used

| Command | Purpose |
|---|---|
| `ssh -T git@github.com` | Verify SSH key authentication to GitHub (`<username>`). |
| `git -C <path> init -b main` | Initialize a Git repository in `<path>` (`-C` runs git in that folder) with default branch `main`. |
| `git remote add origin git@github.com:<username>/<repo>.git` | Link the local repository to your remote GitHub repository over SSH. |
| `git config user.name "<username>"` | Set the commit author name locally for this repository. |
| `git config user.email "<your-email>"` | Set the commit author email locally for this repository. |
| `git config --local --list` | Inspect repository-specific Git settings. |
| `git status -sb` | Check current branch sync and modified/untracked files in short format. |
| `git add .` | Stage new or modified files for the next commit. |
| `git commit -m "<message>"` | Create a commit snapshot with a descriptive message. |
| `git push -u origin main` | Push `main` to GitHub and set upstream tracking (`-u`) for future `git push` runs. |
| `git commit --amend --reset-author --no-edit` | Update the most recent commit (e.g., to fix author metadata or remove accidental text before sharing). |
| `git push --force-with-lease origin main` | Safely update `origin/main` after amending an unshared commit. |

---

## 3. AWS CLI Setup & Verification Commands Used

| Command | Purpose |
|---|---|
| `aws --version` | Confirm AWS CLI v2 is installed and callable from `$PATH`. |
| `aws configure` | Save Access Key ID, Secret Access Key, default region, and output format in `~/.aws/`. |
| `aws configure list` | Show active profile, masked credential source, and configured region. |
| `aws sts get-caller-identity --query 'Arn' --output text` | Verify which IAM user/role is currently authenticated without printing full account metadata. |

---

## Security Takeaways
- Never commit `.env`, `.pem`, `.key`, `.aws/`, or `*.tfvars` files (blocked via `.gitignore`).
- Never place real emails, AWS Account IDs, or access keys in public documentation—always use placeholders like `<username>`, `<your-email>`, or `<account-id>`.
- Use a dedicated **least-privilege** IAM user (like `cli-lab-user` with `ReadOnlyAccess` to start) instead of root or long-lived admin keys.
