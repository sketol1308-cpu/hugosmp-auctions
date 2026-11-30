# HugoSMP Auction Submissions

A small Flask website where community members submit an item, their Minecraft username, and a starting price. The admin dashboard is password-protected.

## Features
- Public auction submission form
- Admin-only dashboard
- Approve / unapprove submissions
- Delete submissions
- SQLite database
- CSRF protection on forms
- Responsive dark gaming-style design

## Run locally (Windows)

1. Install Python 3.10 or newer.
2. Open this folder in VS Code.
3. Open Terminal and run:

   ```bash
   py -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```

4. Set your admin password and secret key in PowerShell (these are for this terminal session):

   ```powershell
   $env:ADMIN_PASSWORD="choose-a-password"
   $env:SECRET_KEY="put-a-long-random-secret-here"
   ```

5. Start the website:

   ```bash
   py app.py
   ```

6. Open http://127.0.0.1:5000
7. Admin login: http://127.0.0.1:5000/admin/login

The local SQLite database is created automatically as `auction.db`.

## Upload to GitHub

1. Create a new **private or public** repository on GitHub.
2. Upload the contents of this folder (not the ZIP file itself).
3. Do not upload `.env` files, passwords, or `auction.db`. The `.gitignore` already excludes these.
4. Keep your admin password private.

## Put it online

GitHub stores the code, but **GitHub Pages cannot run a Python/Flask server**. You need a Python host as well.

One option is Render:
1. Push this project to GitHub.
2. Sign in to Render and create a new **Web Service** from your GitHub repository.
3. Render can use the included `render.yaml` configuration.
4. Set the `ADMIN_PASSWORD` environment variable in Render to a strong password of your own.
5. Deploy. Your public submission page will be at the Render URL, and your dashboard will be at `/admin/login`.

The included Render configuration mounts a persistent disk at `/var/data`, so SQLite submissions can survive normal redeploys. Do not remove that disk if you want to keep the database.

## Important notes
- This is a submission inbox, not a live bidding/payment system.
- Anyone with the public URL can submit a request. Only the admin can view/manage the submissions.
- Keep dependencies updated and use a strong, private admin password.
- For a larger public community, consider adding rate limiting and spam protection.
