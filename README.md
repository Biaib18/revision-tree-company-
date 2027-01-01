# SHMURDAA LLC d/b/a Revision Tree Company • website operations

Primary address is https://revisiontreecompany.com/. The website is a static directory. It needs no application server or database. The business contact is Robert at 505-301-0830. Keep the owner in control of the registrar, Git repository, hosting, mailbox, search and advertising accounts.

## Release status

This package contains the independent build and deployment recipe. It does not prove that a hosting or DNS change has occurred. Before going live, confirm the recipient, configure the web form and verify delivery. Until that happens the default build prepares a text message for the customer to send and offers direct phone links. No online callback button appears without a configured endpoint. Use real, authorized job photos only. The homepage photograph is the approved crew image. Never add unverified equipment, credentials or hours. Stump grinding is subcontracted.

## Run, edit and move the site

Python 3.9 or later builds the site with the standard library. The prebuilt public directory works without Python. In the repository root run these commands.

```sh
python3 build.py
python3 checks/site.py
python3 checks/callback.py
node checks/mail.test.js
node checks/sms.test.js
python3 -m http.server 4173 --bind 127.0.0.1 --directory public
```

Open http://127.0.0.1:4173/ locally. For full layout tests, use a development environment with Playwright for Python and Chromium installed. Run `python3 checks/layout.py` with the server running and `python3 checks/flow.py` for the separate intercepted form test. Set AXE_PATH to a local copy of axe-core to include automatic accessibility checks. None of these tests sends a message.

- Edit service and area content in src/content.py. Change FAQ, estimate, privacy and card text in src/*.html. Shared navigation, HTML and SEO generation live in build.py.
- Style, interactions, artwork, public IndexNow proof file and error page live in public/. Rebuild generated HTML after each source change. If editing slugs, remove obsolete output folders and create permanent redirects on the host. Update the expected site inventory in checks/site.py.
- To migrate, copy only public/ to the new site's document root. Enable directory index.html, a real 404 status with 404.html, HTTPS and the headers in render.yaml. Redirect HTTP and www to the apex over HTTPS, preserving paths. Do not use a catch-all homepage rewrite. Keep absolute paths rooted at the domain.
- If a different form service is selected, update the allowed destination and validation in build.py, the privacy notice, CSP and tests together. Keep the phone and SMS fallbacks. No AI or platform-specific website runtime is required.

## Connect callback delivery

1. Confirm the owner-approved receiving inbox. In the owner's Google account, create a standalone project at https://script.google.com/ and paste mail/Code.gs. Set the script property ESTIMATE_TO to the approved inbox in Project Settings. Do not place the inbox, credentials, tokens or app passwords in the frontend or repository.
2. Run sendMailTest as the owner. Authorize only the reviewed script. Confirm receipt of the clearly labeled setup message. Check quotas at https://developers.google.com/apps-script/guides/services/quotas. The published consumer allowance at review was 100 recipients per day, shared with other scripts under that account. Quotas can change.
3. Deploy a web app that executes as the owner and accepts anonymous requests. Use the public /exec URL, never a development or editor link. If the account forbids anonymous web apps, leave this feature disabled until a supported mail endpoint is provisioned. Keep the script project private.
4. Set the host's build environment variable ESTIMATE_ENDPOINT to the public /exec URL and rebuild. This URL is public by design. The fixed destination stays in script properties. The handler rejects invalid input, links, honeypot submissions and rapid duplicate numbers. Short-lived cache counters limit volume but can be evicted. The handler sends plain text without attachments. It does not store a customer database. Quota, authorization and mailbox filters can prevent delivery.
5. From a signed-out browser submit the site form with service Tree removal, area Four Hills, callback 505-555-0100 and notes starting with [TEST] Website delivery check. Do not call. Add a unique timestamp. Check the actual destination including spam. Match the timestamp, callback and fields. Record receipt time and message ID privately. Repeat on the custom domain after switching. A success screen does not prove inbox delivery.
6. If needed, edit the Apps Script deployment to a new version while retaining its URL. On failure remove ESTIMATE_ENDPOINT and rebuild to restore call and text only. Keep prior working versions until verification.

## Deploy to Render

- The deployed site is https://revision-tree-company.onrender.com/. It uses a direct Static Site connection to GitHub. Manage the existing site in Render. The fresh-install guidance below is for recovery only. Avoid a second service. The browser enforces a content security policy in the HTML, with frame restrictions and other HTTP headers configured separately at the host.
- Use DNS verification for a Search Console Domain property. For URL-prefix verification by HTML tag, set GOOGLE_SITE_VERIFICATION to the content value supplied by Google and redeploy. Keep it set for future builds. This is a public proof value. Never use an account credential here.
- Source repository https://github.com/Biaib18/revision-tree-company- on the main branch. Keep account data, DNS exports, credentials and backup bundles out of this public repository. Grant the hosting integration access only to the website repository.
- In https://dashboard.render.com/ check the workspace, unpaid static hosting allowance, remaining included domains, build minutes and bandwidth. Check billing safeguards. Stop before any additional fee. Choose New Blueprint with this repository and render.yaml. Review the plan for a single static site and no paid services. Alternatively create one Static Site on main using `python3 build.py`, directory `public` and copy all headers from render.yaml in the dashboard. Choose one deployment method.
- Configure ESTIMATE_ENDPOINT as above. Confirm the serving commit, status, /tree-removal/, /privacy/, a missing page, /robots.txt, /sitemap.xml and the real estimate delivery on the assigned Render hostname. Enable the custom domain only after checking fee allowances and successful tests. Keep the old site serving until cutover.
- Download or record the entire current DNS zone and forwarding settings from Namecheap before changing anything. Check contact verification and auto-renew with the owner. Do not modify mail, unrelated hosts, or nameservers.
- Add revisiontreecompany.com as the primary custom domain first. Check that Render includes www and redirects it to the apex. Follow the values Render shows during verification. As of review, https://render.com/docs/configure-namecheap-dns specifies one A record at @ pointing to 216.24.57.1 and a CNAME at www pointing to the assigned Render hostname without protocol or slash. Set a short TTL if available. Replace only the prior web targets. Check for conflicting redirects, ALIAS or IPv6 web records. Keep all MX, SPF, DKIM, DMARC, forwarding and unrelated TXT records. If restrictive CAA exists, follow the host's current certificate guidance.
- Verify both domains in Render and wait for managed certificates. Confirm HTTP redirects to HTTPS, www redirects to apex and subpage paths survive. Run `python3 checks/live.py`. Retest contact and mail separately. After DNS convergence and a stable period, disable the alternate Render hostname if supported and remove legacy web bindings only after rollback access is secured. Avoid orphaned domain bindings.

## Rollback, backups and recovery

Keep a known-good tag after each verified release. Use the Render deploy history to roll back and revert the offending commit in Git before the next automatic deploy. Recheck live pages and delivery. For a failed DNS switch restore the exact pre-change web records from the saved zone while the previous host still serves the domain. Do not alter email records. Never point a domain to an unclaimed target.

Store two private copies of the ZIP or Git bundle on separate owner-controlled media. After changes run `git bundle create revision-tree-company.bundle --all` outside the published directory, then `git bundle verify revision-tree-company.bundle`. Also save an owner-only copy of DNS, billing and script settings in a secure vault. Backups exclude credentials and visitor messages. Restore to a temporary folder quarterly and run the local tests.

Use owner-controlled recovery email and multifactor authentication for Namecheap, GitHub, Render and Google. Store recovery codes offline. Grant collaborators narrowly scoped access and remove departed users. To recover, secure the recovery mailbox first, use each provider's account recovery, then review DNS, Git deploy permissions, script authorizations, forwarding and payment status. Rotate exposed credentials. Keep the registrar receipt for support.

## Monitoring and maintenance

- After go-live run checkSite once in the Google script, then add a 15-minute time trigger if desired. Confirm owner alert delivery by testing on a copy with a deliberately failing test URL. This checks HTML markers and HTTPS. It cannot prove that mail is delivered. A trigger is not active merely because code exists.
- Weekly, review leads, spam, unresolved delivery failures, webmaster messages and service uptime. Check host usage and script quotas.
- Monthly, test the form through to inbox, call and text links, menus, mobile layout and important URLs. Check Search Console indexing and the Business Profile. Remove obsolete inquiries consistent with records obligations.
- Quarterly, restore the backup, verify TLS, update descriptions and approved photos, review access and rerun checks. Strip location metadata and remove faces, addresses and license plates before publishing project photos.
- At least 45 days before domain expiry, verify billing method, contact verification, renewal amount and auto-renew. Check the renewal receipt and new registry expiry afterward.

See operations/search.md for the organic search release procedure.

See [customer reviews](reviews/README.md) for independent storage, notification setup, moderation, privacy and release checks.

## Project photos and reviews

Edit src/permissions.json, then rebuild. Only approved, privacy-reviewed web copies belong in public/projects. A pair has two images in chronological order with independent visual evidence. An original is an already labeled comparison and must stay intact. A field photo needs no partner. An empty review body preserves a rating without inventing comments. The review links open complete, surname-redacted screenshots. Keep original files, customer identifiers, location metadata and album URLs out of version control.

The catalog, text, images and native links are static. Local JavaScript provides filtering, progressive display and keyboard navigation. Neither a login nor an AI service is required. With a local web server on port 4173, run python3 checks/gallery.py and python3 checks/layout.py. Run python3 checks/review_ui.py separately for simulated submissions. Update expected counts only after reconciling new assets with source records.

### Email draft release

The public business email address is owner-approved. Contact options include call, text, copy and email. No automatic server mail is implied. For this mode use `python3 checks/live.py --email-draft`. Run `python3 checks/email_ui.py https://revisiontreecompany.com/ TESTREFERENCE` to verify the mobile and desktop mail handoff. This does not send. Confirm a unique test in the intended inbox separately. Reserve plain checks/live.py for deployments with automatic callback enabled. The XML sitemap associates approved original work photos with the homepage and with each service or area page that links to them. Edit src/projects.py for photo choices and project text. Match the actual dimensions of the preview and original. A photo illustrates the type of work without identifying a customer or claiming the job took place in a particular city. Submit only page locations from the sitemap to IndexNow. The yard cleanup page uses the existing Yard cleanup form option, with the same contact modes as the other service pages.

### Gallery delivery and mobile estimates

The build includes small WebP previews under public/previews. After changing approved project photos run `sh operations/previews.sh` with Node and ImageMagick installed, review the previews and commit them with the originals. Remove unused previews when retiring a photo. The normal Python build uses checked-in files. The project viewer, direct links and image sitemap use full originals. With scripting disabled the browser loads native linked previews.

Run checks/cleanup.py to verify estimate selection, photo links and urgent call options. Run checks/gallery.py with the local test server to check that only the crew photo loads initially, all 31 originals remain accessible and the enlarged images use the original URLs. City pages suggest an editable service location. Emergency work goes directly to the phone line. Estimates are drafts and require the visitor to send them.

### Business identity and customer notices

The builder uses a single legal name and trade name for the service pages, estimate form, structured data, notices and 404. Edit the notice sources in src/terms.html and src/privacy.html. Update the revision date in build.py when publishing changes. Callback and online review disclosures follow the enabled features. Keep the 30-day estimate window in the FAQ and estimate terms consistent with business practice.

Run `python3 checks/notices.py` with the local test server and default draft-only build. This checks links, consent and the exact attempted SMS handoff without sending a review. An optional argument selects the deployed site URL. Run it only on a draft-only site. A website notice cannot substitute for transaction-specific customer paperwork.

### Estimate checks

Run `node checks/clipboard.test.js` for delayed clipboard results and `python3 checks/guides.py http://127.0.0.1:4173` for city estimate links and unsent drafts.
Run `python3 checks/junk.py` with the local test server or append a deployed origin to check the junk removal page, service menu, photos and copyable draft. It sends no messages.

### Brand artwork

The header uses an outlined vector wordmark and a pine emblem. Edit src/wordmark.svg and src/mark.svg, then run python3 build.py. The build creates public/revision.svg and the matching public/pine.svg browser icon. Both work without a font download or external service.

### Website design and navigation

The homepage reuses the original crew WebP. The project gallery loads other images on demand. The line icons live in src/cards.html. Growth rings in public/rings.svg and the 1200 × 630 sharing image in public/revision-share.jpg are local. The two Sandia files remain available to old links. The service area uses public/ridge.svg. The build makes a reversed footer logo from the same SVG source as the masthead. The navigation in public/nav.js supports touch and keyboard interaction, with a native disclosure for the services menu. Small screens show the call and estimate bar between the opening section and the request form.

DM Sans and Newsreader are self-hosted Latin variable fonts from Fontsource, under the SIL Open Font License. The font files and licenses live in public/fonts. There is no external font request, CDN library, tracking pixel or third-party widget. Keep the license files alongside the fonts. The featured flag on approved reviews controls initial placement only. Year filters and the full archive include every approved review.

After building, run python3 checks/navigation.py against the local test server, or append a deployed origin. Run checks/layout.py with AXE_PATH pointing to a local axe.min.js to test accessibility. The browser test serves this file only in the test context, keeping the production content security policy intact.
