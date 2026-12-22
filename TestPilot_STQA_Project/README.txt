TESTPILOT — AUTOMATIC WEBSITE TESTING & QA

WHAT IT DOES
1. Enter only a public website URL. No software requirements or manual test cases are needed.
2. TestPilot opens the website in Chromium and inspects its live DOM.
3. It automatically generates test cases from discovered page elements and runs safe checks.
4. It displays PASS / FAIL results, detected issues, coverage notes and a PDF report.

AUTOMATED CHECKS
- Website HTTP response and page navigation
- Document title and primary H1 heading
- Discovered links and their HTTP responses (sampled)
- Buttons: visibility and enabled state (not clicked)
- Forms and fields, required-field validity, field identifiers
- Desktop and mobile horizontal overflow
- Image loading and alt attributes
- Uncaught browser JavaScript errors

IMPORTANT LIMITATIONS
- This is a deterministic DOM/browser-based academic QA prototype, not an AI model that understands every business requirement.
- It does not automatically submit forms, click potentially destructive controls, log in, solve CAPTCHA, make purchases, or test protected multi-step workflows.
- A website may load differently due to bot protection, authentication, network restrictions or dynamic content.
- Only test websites you own or are authorized to assess.

RUN ON WINDOWS
1. Extract this ZIP.
2. Double-click run_windows.bat.
3. Wait for dependency installation and the Playwright Chromium browser setup.
4. Open http://127.0.0.1:5000 in Chrome.
5. Enter a website URL and click “Generate & run tests”. Keep the terminal open while testing.

REQUIREMENTS
Python 3.10+ recommended. The launcher installs packages listed in requirements.txt.
