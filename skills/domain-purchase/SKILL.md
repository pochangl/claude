---
name: domain-purchase
description: Recommend domains to buy for a site and say where each one can be bought. Cloudflare Registrar does not sell .tw — a .tw domain is bought from a TWNIC-accredited registrar and can still use Cloudflare for DNS. Triggers on "推薦 domain", "買 domain", "買網域", "買網址", "domain 可以買", "which domain should I buy", "register a domain", ".tw", "/domain-purchase".
---

# Domain Purchase

## Rule: say where each TLD is bought

Every recommended domain comes with where it can be bought. Never list a
registrar for a TLD it does not sell.

- **Cloudflare Registrar does not sell `.tw` (or `.com.tw`).** Never suggest
  buying a `.tw` domain on Cloudflare.
- `.tw` / `.com.tw` are bought from a TWNIC-accredited registrar, e.g.
  PChome 買網址, 中華電信 HiNet 網址註冊, 網路中文 (net-chinese).
  `.com.tw` needs a company or business registration.
- `.com` / `.net` and other common gTLDs can be bought on Cloudflare.
- For any other TLD, do not assume a registrar sells it; say it must be
  checked on the registrar's site.

**Why:** a `.tw` recommendation once said "check it on Cloudflare", which the
user cannot do — Cloudflare Registrar has no `.tw`.

## A .tw domain can still use Cloudflare

Buy it at the Taiwanese registrar, then set its nameservers to the two
Cloudflare gives on adding the site. DNS, SSL and CDN then run on Cloudflare's
free plan; only registration and renewal stay with the registrar. Say this
whenever a `.tw` is recommended to a user who runs other sites on Cloudflare.

If the user wants everything in Cloudflare (registrar included), recommend
`.com` / `.net` options instead of `.tw`.

## Checking whether a domain is free

`whois` may not be installed; `dig` is. NXDOMAIN with no NS records means the
domain is *probably* unregistered:

```bash
for d in example.tw example.net; do
  echo "$d $(dig $d @8.8.8.8 +noall +comments | grep -o 'status: [A-Z]*')"
done
```

This is a hint only (a domain can be registered with no DNS). Tell the user
the registrar's own search is the final answer.

## Prices

Do not quote prices from memory. Say a figure is unverified, or point the user
to the registrar's price page.
