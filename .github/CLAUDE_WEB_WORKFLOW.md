# Claude Code Web Workflow

This document describes how to work with branches created by Claude Code Web, which cannot commit or merge pull requests directly.

## Overview

**Claude Code Web** can create and push branches with proposed changes but cannot:
- Create pull requests
- Merge branches
- Create git tags
- Delete branches

**Claude Code CLI** can perform all git operations and is the recommended tool for completing work started by Claude Code Web.

---

## Workflow

### 1. Detecting Claude Code Web Branches

Claude Code Web creates branches with the naming pattern:
```
claude/<description>-<session-id>
```

**Example:**
```
claude/repo-review-documentation-0144WdTJUn1kDGqaVv7sWymL
```

#### Check for Branches Regularly

```bash
# Fetch all remote branches
git fetch --all

# List Claude Code Web branches
git branch -r | grep "claude/"

# Using gh CLI to check for any draft PRs
gh pr list --state all
```

### 2. Reviewing Claude Code Web Branches

When you receive a URL like:
```
https://github.com/Engram-Labs-UK/engram-framework/pull/new/claude/branch-name
```

#### Option A: Review in Browser
- Click the URL to see the GitHub compare view
- Review file changes in the web interface

#### Option B: Review via Command Line

```bash
# Fetch the branch
git fetch origin

# View summary of changes
git diff --stat main...origin/claude/branch-name

# View commit history
git log --oneline main..origin/claude/branch-name

# View detailed changes
git diff main...origin/claude/branch-name

# View specific file from branch
git show origin/claude/branch-name:path/to/file.md
```

### 3. Merging Strategies

Choose the appropriate strategy based on the nature of the changes:

#### Strategy A: Merge Commit (Preserves Full History)

**Use when:** You want to preserve all individual commits from Claude Code Web

```bash
git checkout main
git merge --no-ff origin/claude/branch-name -m "Merge: Description of changes"
git push origin main
git push origin --delete claude/branch-name
```

**Advantages:**
- Complete commit history preserved
- Clear audit trail
- Easy to revert entire feature

**Disadvantages:**
- More commits in history
- Can be noisy for minor changes

#### Strategy B: Squash Merge (Clean History)

**Use when:** You want a single commit for all changes

```bash
git checkout main
git merge --squash origin/claude/branch-name
git commit -m "Detailed description of all changes"
git push origin main
git push origin --delete claude/branch-name
```

**Advantages:**
- Clean, linear history
- One comprehensive commit message
- Easier to understand in git log

**Disadvantages:**
- Loses individual commit details
- Can't easily revert partial changes

#### Strategy C: Cherry-Pick (Selective Integration)

**Use when:** You only want specific commits from the branch

```bash
git checkout main

# List commits to choose from
git log main..origin/claude/branch-name --oneline

# Cherry-pick specific commits
git cherry-pick <commit-hash-1>
git cherry-pick <commit-hash-2>

git push origin main
git push origin --delete claude/branch-name
```

**Advantages:**
- Maximum control over what gets merged
- Can reorder or skip commits

**Disadvantages:**
- More manual work
- May create merge conflicts

### 4. Using Claude Code CLI as Merge Assistant

When working with Claude Code CLI, you can delegate the entire merge workflow:

**You:** "Can you merge the claude/branch-name branch?"

**Claude Code CLI will:**
1. Fetch the branch
2. Show you a summary of changes
3. Ask for merge strategy preference (if needed)
4. Merge with proper commit messages
5. Update tags if it's a release
6. Clean up the branch
7. Push all changes

**Example conversation:**
```
User: "Check for Claude Code Web branches and merge any pending work"

Claude: "I found branch claude/repo-review-documentation-0144WdTJUn1kDGqaVv7sWymL
         with 2 commits adding release documentation.

         Changes:
         - CHANGELOG.md (29 additions)
         - release-notes/v2.0.0.md (215 additions)

         Would you like me to merge this? (merge/squash/review)"

User: "merge"

Claude: [Executes merge, updates tags, cleans up branch]
        "✅ Merged and pushed to main. Branch deleted."
```

### 5. Best Practices for This Repository

#### For Documentation Changes
- **Strategy:** Squash merge
- **Reason:** Keeps history clean, documentation iterations not critical

#### For Feature Development
- **Strategy:** Merge commit
- **Reason:** Preserves development history for future reference

#### For Release Preparation
- **Strategy:** Merge commit
- **Reason:** Full commit history important for release notes and audit trail

#### For Bug Fixes
- **Strategy:** Squash merge
- **Reason:** Focus on the fix, not the debugging iterations

### 6. Handling Conflicts

If Claude Code Web branch conflicts with main:

```bash
git checkout main
git checkout -b resolve-claude-conflicts
git merge origin/claude/branch-name

# Resolve conflicts in your editor
git add .
git commit -m "Merge claude/branch-name with conflict resolution"

git checkout main
git merge resolve-claude-conflicts
git push origin main
git branch -d resolve-claude-conflicts
git push origin --delete claude/branch-name
```

Or ask Claude Code CLI:
```
"Merge claude/branch-name and help me resolve any conflicts"
```

### 7. Communication Patterns

#### Effective Pattern
1. **Claude Code Web** creates branch with changes
2. **You** share the branch URL or name
3. **Claude Code CLI** reviews, merges, and cleans up
4. **You** verify and approve the result

#### Example Messages to Claude Code CLI

**Discovery:**
- "Check for any pending Claude Code Web branches"
- "Are there any claude/* branches I should review?"

**Review:**
- "Show me what changed in claude/branch-name"
- "Compare claude/branch-name to main"

**Merge:**
- "Merge claude/branch-name using squash strategy"
- "Merge the latest claude branch for v2.0.0"
- "Cherry-pick commits X and Y from claude/branch-name"

**Cleanup:**
- "Delete all merged claude/* branches"
- "Clean up old Claude Code Web branches"

### 8. Automation Checklist

Before asking Claude Code CLI to merge:

- [ ] Branch name follows `claude/*` pattern
- [ ] Changes align with current work or release
- [ ] No obvious conflicts with main
- [ ] Commit messages are descriptive enough
- [ ] Changes are related (not mixing features and fixes)

Claude Code CLI will handle:

- [ ] Fetching latest changes
- [ ] Reviewing diff and commit history
- [ ] Choosing appropriate merge strategy
- [ ] Writing comprehensive commit messages
- [ ] Updating tags (if release-related)
- [ ] Pushing changes
- [ ] Deleting merged branches
- [ ] Verifying final state

### 9. Troubleshooting

#### Branch Not Found
```bash
# Ensure you've fetched all remotes
git fetch --all

# Check if branch exists
git ls-remote origin | grep claude
```

#### Merge Conflicts
- Ask Claude Code CLI to help resolve
- Or manually resolve and commit

#### Accidentally Merged Wrong Branch
```bash
# Reset to previous state (if not pushed)
git reset --hard HEAD~1

# If already pushed (use with caution)
git revert -m 1 HEAD
git push origin main
```

### 10. Quick Reference

| Task | Command |
|------|---------|
| List claude branches | `git branch -r \| grep "claude/"` |
| View branch changes | `git diff main...origin/claude/branch` |
| Merge (preserve history) | `git merge --no-ff origin/claude/branch` |
| Merge (squash) | `git merge --squash origin/claude/branch` |
| Delete remote branch | `git push origin --delete claude/branch` |
| Ask CLI to merge | "Merge claude/branch-name" |

---

## Summary

**Claude Code Web** starts the work by creating feature branches.

**Claude Code CLI** completes the work by merging, tagging, and cleaning up.

**You** oversee the process and make strategic decisions.

This division of labour allows you to leverage both interfaces effectively while maintaining a clean, well-documented git history.

---

**Last Updated:** 2025-12-27
**Framework Version:** 2.3.0
