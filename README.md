# TP
# Project Workspace & AI Agent Instructions

> **CRITICAL NOTICE FOR AI AGENTS (GLM / Z-Code / Autonomous Agents):**
> Read and strictly follow all rules in this file before executing any command, creating files, or modifying the repository.

---

## 1. Temporary Workspace Rule (Mandatory)
To prevent accidental loss of progress or environment resets, **all active development, testing, and experiments MUST happen inside a dedicated temporary project directory**:

- **Working Directory:** `./temp_project/`
- **Rule 1:** Upon starting a session, check if `./temp_project/` exists. If not, create it (`mkdir -p temp_project`) and work exclusively inside it.
- **Rule 2:** NEVER modify, delete, or overwrite files in the root directory unless explicitly instructed by the user to promote code from `./temp_project/` to production.
- **Rule 3:** Do NOT treat `./temp_project/` as disposable garbage—preserve all progress inside it across steps.

---

## 2. Anti-Wipe & Destructive Command Protection
You are **STRICTLY PROHIBITED** from cleaning, resetting, or wiping the environment when encountering errors.

### Forbidden Commands (NEVER RUN):
- `rm -rf` (especially on `./`, `./temp_project`, or parent directories)
- `git clean -fd` or `git clean -fdx`
- `git reset --hard`
- `git checkout -- .`

### Error Recovery Protocol:
If you encounter a build error, dependency conflict, or failing test:
1. **DO NOT** delete the folder and start over.
2. Inspect the exact error log.
3. Fix the specific broken file or dependency incrementally.
4. Ask the user for guidance if stuck after 2 attempts.

---

## 3. Progress Preservation (Auto-Checkpoints)
Because sandbox environments may timeout or reset, you must save progress continuously:

1. **Incremental Commits:** After completing every small working feature or file inside `./temp_project/`, immediately stage and commit your changes:
   ```bash
   git add temp_project/
   git commit -m "checkpoint: [brief description of progress]"
   ```
2. **State Tracking:** Maintain a `PROGRESS.md` file inside `./temp_project/PROGRESS.md` listing:
   - What has been completed.
   - What is currently in progress.
   - The exact next step to take if the session restarts.
3. **Session Start Check:** Whenever you start or resume a task, read `./temp_project/PROGRESS.md` first so you never repeat or overwrite existing work.

---

## 4. Quick Setup for the Agent
Run this check at the beginning of your workflow:
```bash
mkdir -p temp_project
touch temp_project/PROGRESS.md
git status
```
