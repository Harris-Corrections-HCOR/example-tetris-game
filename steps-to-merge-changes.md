# Steps to Merge Changes

This repo's `main` branch is protected — direct pushes are blocked, and all
changes must go through a pull request. Follow these steps to make a change,
open a PR, merge it, and pull the result locally to test.

## 1. Create a branch for your change

```sh
git checkout main
git pull origin main
git checkout -b my-feature-branch
```

## 2. Make your change

Edit the files as needed (e.g. `tetris.py`, `README.md`).

## 3. Stage, commit, and push

```sh
git add -- tetris.py  # Replace tetris.py with the paths you intend to commit.
git diff --cached
git commit -m "Describe your change"
git push -u origin my-feature-branch
```

## 4. Create the pull request

```sh
gh pr create --base main --head my-feature-branch --title "Your title" --body "Description of the change"
```

(Or follow the URL GitHub prints after the push, e.g. `.../pull/new/my-feature-branch`.)

## 5. Merge the pull request

Once reviewed/approved:

```sh
gh pr merge my-feature-branch --merge
```

Use `--squash` or `--rebase` instead of `--merge` if you prefer a different
merge strategy.

## 6. Pull the merged changes locally to test

```sh
git checkout main
git pull origin main
```

## 7. Clean up the branch (optional)

```sh
git branch -d my-feature-branch
git push origin --delete my-feature-branch
```

GitHub often auto-deletes the remote branch after merge.

## 8. Test

Run the app against the updated `main`:

```sh
.\.venv\Scripts\python.exe tetris.py
```
