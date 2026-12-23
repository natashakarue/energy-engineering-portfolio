# Setting up this repository on GitHub

Do these steps from Natasha's own computer and her own GitHub account.

## 1. Account

1. Sign up at github.com with your own email. Pick a professional username, such as `natashakarue`.
2. Add a photo, your name, "Nairobi, Kenya" and your LinkedIn link to your profile.

## 2. Install

- Git: https://git-scm.com/downloads
- GitHub Desktop (easiest): https://desktop.github.com

## 3. Set your name on commits

```bash
git config --global user.name "Natasha Karue"
git config --global user.email "your-email@example.com"
```

## 4. Publish the portfolio

With GitHub Desktop: **File → Add local repository** → choose this folder → **Create repository** → **Publish repository** (untick "Keep this code private").

Or from the command line, inside this folder:

```bash
git init
git add .
git commit -m "Initial portfolio"
git branch -M main
git remote add origin https://github.com/natashakarue/energy-engineering-portfolio.git
git push -u origin main
```

## 5. Profile page

1. Create a new **public** repository named exactly the same as your username.
2. Copy `profile-readme/README.md` into it.
3. On your profile, **pin** `energy-engineering-portfolio`.

## 6. Before every upload, check

- No employer documents, drawings, photos, readings or internal data (KETRACO, Kenya Airways or anyone else)
- No phone numbers, ID numbers or referee details
- Team projects: teammates agree, and they're named
- Large files: PDFs and DWGs under 25 MB each

## 7. Keep it alive

Commit small updates every week. A steady record of commits says more than one big upload.
