# Pointing memosim.com at GitHub Pages (Cloudflare DNS)

The site is already deployed. GitHub Pages has `memosim.com` configured, the `gh-pages` branch is
serving, and GitHub returns 200 with our HTML when asked for that hostname. The only missing piece is
DNS, because nameserver changes sit behind the registrar login.

Estimated time: 10 minutes of clicking, then 5–60 minutes of propagation.

## 1. Add the domain to Cloudflare (free)

1. Sign in at <https://dash.cloudflare.com> → **Add a site** → `memosim.com` → plan **Free**.
2. Cloudflare scans for existing records (it will find the parked ones, if any) and then shows **two
   nameservers**, for example `ada.ns.cloudflare.com` and `bob.ns.cloudflare.com`. Copy both.

## 2. Import the records

In **DNS → Records → Import**, paste the file [`memosim.com.zone`](./memosim.com.zone) from this folder.
If the importer refuses, add these nine records by hand:

| Type | Name | Content | Proxy |
|---|---|---|---|
| A | `@` | `185.199.108.153` | DNS only |
| A | `@` | `185.199.109.153` | DNS only |
| A | `@` | `185.199.110.153` | DNS only |
| A | `@` | `185.199.111.153` | DNS only |
| AAAA | `@` | `2606:50c0:8000::153` | DNS only |
| AAAA | `@` | `2606:50c0:8000::154` | DNS only |
| AAAA | `@` | `2606:50c0:8000::155` | DNS only |
| AAAA | `@` | `2606:50c0:8000::156` | DNS only |
| CNAME | `www` | `memosim.github.io` | DNS only |

**Proxy must be off (grey cloud) on all of them** until GitHub has issued the certificate. A proxied
record in front of Pages breaks ACME validation and leaves you with a certificate error.

## 3. Change the nameservers at the registrar

The domain is registered with **PDR Ltd. (PublicDomainRegistry / ResellerClub)** and currently uses
`NS1.WHOIS.COM` and `NS2.WHOIS.COM`. In the registrar's control panel, open the domain and replace those
two with the Cloudflare pair from step 1. This is the only step that needs the registrar account; it does
not transfer the domain, and the expiry date (15 November 2027) does not change.

## 4. Wait, then verify

Propagation is usually minutes, worst case a day. Check with:

```bash
dig +short NS memosim.com        # should list *.ns.cloudflare.com
dig +short A memosim.com         # should list 185.199.10x.153
curl -I https://memosim.com      # 200, certificate for memosim.com
```

## 5. Turn on HTTPS enforcement

> **Done, 3 December 2026.** The zone is proxied (orange cloud on all nine records), SSL/TLS mode is
> **Full**, and Always Use HTTPS is on. The certificate is Cloudflare's Universal SSL for `memosim.com`
> (Let's Encrypt, expires 3 March 2027). GitHub's own certificate request was abandoned: with the proxy in
> front, GitHub cannot complete domain validation, so it will stay in `new` indefinitely. Do not switch the
> proxy off without expecting the certificate warning to return.


Once `https://memosim.com` answers 200 with a valid certificate, Pages can be told to redirect all HTTP
traffic. From this repository:

```bash
gh api -X PUT repos/MemoSim/site/pages -F https_enforced=true
```

Then re-check: `curl -I http://memosim.com` should return **301** to the `https://` URL.

## Optional: a mailbox on the domain

With DNS on Cloudflare: **Email → Email Routing → Enable**, add `hello@memosim.com`, and forward it to
the Gmail address you already publish. Free, and it lets the site drop the personal address. Update
`CONTACT` in `infra.py`, run `./deploy.sh`, done.

## Why not Cloudflare Pages, Vercel or Netlify

Measured from an Iranian connection: GitHub Pages answered in 0.62 s, Netlify in 0.63 s, Vercel timed
out, and `pages.dev` did not resolve at all. GitHub Pages also keeps the installers and the site on one
account. Cloudflare stays in this plan as DNS only — which is free and works everywhere.
