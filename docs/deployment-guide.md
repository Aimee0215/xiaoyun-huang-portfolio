# Deployment guide — GitHub Pages

**Status (26 December 2026): not verified as published.** The owner has created the GitHub repository and attempted a push; the push was rejected because the token lacked `workflow` scope and the commit also contained a 90 MB thesis PDF that has since been removed from this project. Fix those blockers and follow these steps again. GitHub Pages on a free account serves from a **public** repository, so everything committed here (including the CV PDF, data files and docs) becomes public.

## 0. Prerequisites

- A GitHub account and Git installed (https://git-scm.com).
- This project folder, with `index.html`, `downloads/xiaoyun-huang-cv.pdf` and `.nojekyll` present.
- The thesis is an external pCloud link configured by `profile.thesis_url`; there is no thesis PDF in this folder and it must not be committed. Confirm the share is public before publishing.
- A final decision on the URL (below), because it is written into `data/profile.json` (`site_url`) for canonical, Open Graph image and sitemap tags.

## 1. Choose the URL shape

| Option | Repository name | Published URL |
|---|---|---|
| A. Project site (recommended) | `xiaoyun-huang-portfolio` | `https://USER.github.io/xiaoyun-huang-portfolio/` |
| B. User site | `USER.github.io` | `https://USER.github.io/` |

Either way all site paths are relative, so the same build works under both URLs and under a custom domain.

## 2. First local commit

Run inside the project folder (not its parent):

```powershell
cd D:\cyihe\Documents\deepseek-harness\personal-folder\xiaoyun-huang-cv-website\xiaoyun-huang-portfolio
python scripts/build.py
python scripts/validate.py
git init -b main
git status
```

Check `git status` before committing:

- The source CV (`../cv (20).pdf`) must **not** appear (it is outside this folder by design).
- `downloads/xiaoyun-huang-cv.pdf` must appear; the thesis file must not appear (it is an external link).
- `index.html` and `checks/site.md` show the latest `pass`.

```powershell
git add .
git commit -m "Add academic portfolio for Xiaoyun Huang"
```

Create an **empty** repository on GitHub (no README, no .gitignore, no licence), then:

```powershell
git remote add origin https://github.com/USER/xiaoyun-huang-portfolio.git
git push -u origin main
```

## 3. Turn on GitHub Pages

### Method A — deploy from a branch (simplest)

1. Repository → **Settings** → **Pages**.
2. **Build and deployment** → Source: **Deploy from a branch**.
3. Branch: `main`, folder: `/(root)` → **Save**.
4. Wait 1–3 minutes; the URL appears at the top of the Pages settings. The `.nojekyll` file stops Jekyll from processing the site.
5. Every later push to `main` republishes automatically.

### Method B — GitHub Actions workflow (included)

The repository contains `.github/workflows/pages.yml`. On each push to `main` it rebuilds `index.html` from `data/*.json`, runs the validator and deploys the result.

1. Repository → **Settings** → **Pages** → Source: **GitHub Actions**.
2. Push (or run the workflow manually under **Actions** → *Deploy portfolio to GitHub Pages* → *Run workflow*).
3. Check the workflow log: both "Rebuild" and "Validate" must pass before the deploy job runs.

If you push with a personal access token, it needs the `workflow` scope because `.github/workflows/pages.yml` is included; otherwise GitHub rejects the push.

Use one method at a time. Method B is convenient when content is edited directly on GitHub; with Method A, remember to run `scripts/build.py` locally and commit `index.html` before pushing.

## 4. Set the final URL and rebuild (needed for social previews)

Open `data/profile.json` and set:

```json
"site_url": "https://USER.github.io/xiaoyun-huang-portfolio/"
```

(Include the trailing slash.) Then:

```powershell
python scripts/build.py
python scripts/validate.py
git add data/profile.json index.html robots.txt sitemap.xml
git commit -m "Set production site URL"
git push
```

What changes: `<link rel="canonical">`, `og:url`, an absolute `og:image` (`assets/images/og-image.png`), `twitter:image`, `robots.txt` and `sitemap.xml`. With `site_url` empty those tags are intentionally omitted and the validator reports that in `checks/site.md`.

After deploying, confirm:

- `https://USER.github.io/xiaoyun-huang-portfolio/` loads with styles.
- `https://USER.github.io/xiaoyun-huang-portfolio/downloads/xiaoyun-huang-cv.pdf` opens a 2-page PDF.
- `https://USER.github.io/xiaoyun-huang-portfolio/` "Download thesis" links open the external pCloud share in a new tab.
- View source shows the canonical URL and absolute `og:image`.
- The theme toggle and mobile menu work over HTTPS.

## 5. Optional custom domain

1. At the domain registrar add the DNS records GitHub documents (apex A/AAAA records, or a CNAME for `www` pointing to `USER.github.io`). See https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site .
2. Repository → Settings → Pages → **Custom domain**, enter the domain, Save, wait for the DNS check, then enable **Enforce HTTPS** once the certificate is issued (can take hours).
3. GitHub adds a `CNAME` file to the branch. Keep it.
4. Update `site_url` to `https://your-domain.example/`, run `python scripts/build.py` and `python scripts/validate.py`, commit and push.
5. If you later remove the domain, delete `CNAME`, clear `site_url` (or set the github.io URL) and rebuild.

## 6. Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| 404 on the Pages URL | Pages not finished, wrong branch/folder, or repo name ≠ `xiaoyun-huang-portfolio` for a project site | Re-check Settings → Pages; look at the Actions/deployments log; use the URL exactly as shown there. |
| Page loads but has no styling | `index.html` not at the published root, or a renamed `assets` folder | Deploy `/(root)` from this folder; keep folder names lowercase exactly as in the repo. |
| Links/PDF work locally, 404 online | Linux is case-sensitive; a file was renamed with different case | Match the exact case in `href` attributes; re-run `validate.py`. |
| Jekyll build errors / folders starting with `_` missing | Jekyll processing | Confirm `.nojekyll` is committed at the branch root, or switch to Method B. |
| No social preview image | `site_url` empty, so `og:image` is omitted; or crawler cache | Set `site_url`, rebuild, redeploy; re-scrape with LinkedIn Post Inspector / Facebook Sharing Debugger. |
| `validate.py` fails in Actions | Content/privacy rule, missing file or broken anchor | Run `python scripts/validate.py` locally and read `checks/site.md`; fix and push. |
| CV download 404 | `downloads/xiaoyun-huang-cv.pdf` was not committed (check `.gitignore`) | Run `python scripts/build_cv.py`, commit the PDF. |
| Thesis link broken or 404 | pCloud share is private, expired or changed, or `profile.thesis_url` is wrong | Make the pCloud share public, or update `profile.thesis_url` to the new https URL, then rebuild and validate. No local thesis PDF is committed. |
| Push rejected: "refusing to allow a Personal Access Token to create or update workflow `.github/workflows/pages.yml` without `workflow` scope" | Token lacks `workflow` scope | Create a new token with `repo` + `workflow` access (or use browser/gh auth), then push. |
| Git warns "File downloads/xiaoyun-huang-dissertation.pdf is 90.03 MB" or a large-file warning | An earlier commit still contains the local thesis PDF | In the separate clone, remove the file from the commit history before pushing: `git rm --cached downloads/xiaoyun-huang-dissertation.pdf`, `git add -A`, `git commit --amend`, then push. The current project links to pCloud instead. |
| Downloaded CV is outdated | Content changed without rebuilding the PDF | Run `python scripts/build_cv.py`, check the 2-page PDF, commit. |
| `build_cv.py` cannot find a browser | Chrome/Edge not installed or in an unusual location | Install one or set `CHROME_PATH` to the browser executable. |
| Fonts fall back to system serif/sans | Font files missing (case) or blocked | Confirm `assets/fonts/*.woff2` are committed; check DevTools Network for 404s. |
| Custom domain shows "not secure" | Certificate still being issued | Wait; keep Enforce HTTPS off until it is available, then enable it. |
| Old version still shown after push | CDN/browser cache | Hard-refresh (Ctrl+F5); allow a few minutes; check the latest deployment log. |

## 7. Free alternatives

The site is plain static files and deploys unchanged to Cloudflare Pages, Netlify, GitLab Pages or Codeberg Pages (connect the repository; no build command; output directory `/`). GitHub Pages remains the primary recommendation because the repository, workflow and instructions are already set up for it.

**pCloud:** a file-storage/sharing service rather than a website host. Public links generally open a file viewer or download and do not give a normal HTTPS site at a custom domain, so it is not a suitable substitute for GitHub Pages unless its current documentation explicitly offers static website hosting.

## 8. Rollback

- Quick fix: revert the offending commit (`git revert <sha>`, or use the GitHub UI) and push; Pages redeploys.
- Branch deploy: you can also re-run an earlier successful Actions deployment.
- Do not force-push over history that contains private data — see `docs/privacy-checklist.md` for the history caveat.
