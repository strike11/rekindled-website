# rekindledapp.com — Speel

Website of **Speel** (card games for couples and friends), which replaced the Rekindled app in December 2026
on the same App Store listing (id6753715604) and domain.

Pages:
- `/` — landing
- `/support` — FAQ + contact form (`api/contact.js`, sends via Resend)
- `/privacy-policy`, `/terms-of-service` — linked from the app and App Store Connect

- No build step: plain HTML/CSS (`speel.css`), deployed by Vercel from `main`.
- `vercel.json`: clean URLs, redirects from the old Tilda / Rekindled pages.
