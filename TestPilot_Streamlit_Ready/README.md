# TestPilot — Streamlit deployment

A browser-based academic Software Testing & Quality Assurance prototype.

## Deploy on Streamlit Community Cloud

1. Create a **public GitHub repository** named `TestPilot-Auto-QA`.
2. Upload all files and folders from this project to the repository root.
3. Open https://share.streamlit.io/ and sign in with GitHub.
4. Select **Create app**, choose your repository and branch.
5. Set the main file path to `streamlit_app.py`.
6. Deploy. Streamlit installs the Python and Linux dependencies from `requirements.txt` and `packages.txt`.

The Windows `run_windows.bat` launcher is not required. Open the deployed Streamlit URL to use the dashboard.

## Notes

- The first test run may take longer because Playwright downloads Chromium on startup.
- The app tests public pages accessible from the cloud server. Localhost-only websites on your own computer cannot be reached by the deployed app.
- Test only websites you own or are authorized to assess.
- This is a deterministic DOM/browser-based academic QA prototype, not an AI model that understands every business requirement.
- Login, CAPTCHA, purchases, form submission and protected multi-step workflows are not automatically tested.
