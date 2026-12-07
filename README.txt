KING'S WAY — Luxury Heritage Hotel & Tourism Experiences
========================================================
Polonnaruwa, Sri Lanka | Stay Like Royalty. Explore Like a King.

QUICK START
1. Extract the ZIP to a folder. Keep the folder structure intact.
2. Double-click index.html to open the site in a browser. No installation is
   required for the static version. Use START.bat on Windows to run a local
   Python server (if Python 3.10+ is installed), or run: python server.py
3. In the browser use Tour Packages, Destinations, Services, Plan Your Journey.
   Separate pages are included for all three packages.

DESIGN AND CONTENT
- Royal forest green, antique gold and ivory; original crown-inspired logo.
- Responsive mobile/desktop layout, collapsible itineraries, comparison table,
  package detail pages, destination gallery and customizable inquiry form.
- All three price labels initially say Request a Quote. No live operations,
  availability, or confirmed reservations are asserted.
- Meal arithmetic was corrected: 2-day plan has 4 meals (1 breakfast + 2 lunches
  + 1 dinner); 3-day plan has 7 meals (2 breakfasts + 3 lunches + 2 dinners).
  The included Day 1 lunch is shown in both overnight itineraries.

IMAGES — VERSION 2.0
- Seven original decorative travel-poster SVG illustrations are included for offline viewing. They are not accurate archaeological reconstructions or photographs.
- The browser tries the local cached JPEG first, then the verified Wikimedia thumbnail and original. If none load, the labeled illustration remains visible.
- To store real photos on your Windows computer, double-click GET-PHOTOS.bat with internet access. It uses PowerShell and does not require Python. Or run python fetch_photos.py. Refresh the site afterwards.
- The creation environment could not download remote image files, so the ZIP contains the seven illustrations, not the actual JPEG photographs. Photo URLs and source/license credits are included. No image of an actual King's Way property is represented.
- Fonts load from Google when available; fallback fonts work offline.
- The new photo-led homepage includes a manual three-slide hero and a clickable four-image gallery, with destination image viewers and source links.

EDIT CONTENT / PRICES
Open admin.html. Select a package and edit names, descriptions, quote labels,
meal summaries, highlights, inclusions, exclusions and itinerary JSON. Export
config.js, overwrite assets/config.js and reload the website. To publish, upload
that updated file to your hosting provider. This is a local content editor,
not a protected live CMS. Do not enter passwords or private API keys into it.
A developer can also edit assets/config.js directly. IDs and filenames must
remain consistent if package names change. Update comparison notes if meal
inclusions change.

INQUIRY FORM — PREVIEW AND LIVE DELIVERY
The form validates required fields and preselects a package when opened from a
package page. In preview mode it prepares an inquiry with a reference number
and lets the user download it. It explicitly states that nothing was sent.
No customer data is persisted in local storage, and no payment is collected.

To activate email delivery, choose ONE of the following methods:
A. Static hosting + approved hosted form endpoint:
   - Set up an HTTPS form service supporting JSON submissions and CORS.
   - Configure the verified King's Way business email as the recipient in that
     service, and optional acknowledgment there. Obtain its public endpoint.
   - Open admin.html, enter the endpoint and optional business email (for a
     mailto fallback), export config.js, replace assets/config.js and deploy.
   - Test valid and invalid requests with the provider. Never put a secret API
     key in the frontend. The external provider must be configured to return
     an HTTP success only after accepting a request.
B. Optional included Python SMTP backend:
   - Use Python 3.10+; Python 3.11+ recommended. On Windows, install the IANA
     timezone package if needed: py -m pip install tzdata
   - Set environment variables on your server (examples below are placeholders,
     not real values). On Windows PowerShell use $env:NAME='value'; on Linux/macOS
     use export NAME='value'.
       KW_SMTP_HOST = your SMTP host
       KW_SMTP_PORT = 587
       KW_SMTP_MODE = starttls (or ssl with port 465)
       KW_SMTP_USER = SMTP account username
       KW_SMTP_PASSWORD = SMTP credential / app password
       KW_SMTP_FROM = verified sender email address
       KW_BUSINESS_EMAIL = King's Way business email address
       KW_SEND_ACK = 1 (optional acknowledgment email; default off)
       KW_HOST = 127.0.0.1 (default)
       KW_PORT = 8000 (default)
       KW_PUBLIC_ORIGIN = https://your-real-domain (public deployment)
   - Run python server.py. The server enables /api/inquiry automatically when
     the required email configuration exists. It validates input and sends a
     business email using SMTP; optional acknowledgment is sent separately.
   - For public deployment use HTTPS reverse proxy, production process manager,
     spam protection/CAPTCHA and monitoring. The included lightweight HTTP
     server is a prototype, not a hardened production web server. Confirm
     deliverability with real SMTP credentials and business approval.

STATIC HOSTING
Upload the HTML files and assets/ to GitHub Pages, Cloudflare Pages, Netlify,
or another static host. The site requires no build step. The Python server
will not run on static hosting; use method A there, or deploy a proper backend.
Do not upload credentials, .env files or guest inquiries to a public repository.
The local admin page can be omitted from the public deployment.

BEFORE PUBLIC LAUNCH
Confirm hotel and service details, supplier availability, entrance fees, pricing,
business contact email, photo availability, accessibility and travel schedules.
Set up a privacy policy and consent/data retention practices appropriate to the
actual business, secure form processing, and test email delivery. No confirmed
rates, hotel imagery or actual business email were supplied.
