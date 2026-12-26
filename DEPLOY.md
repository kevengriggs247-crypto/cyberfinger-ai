# Deploying Cyberfinger AI

Cyberfinger AI by Keven Griggs is a dependency-free Python web app
(`app.py` + `cyberfinger.py`). It binds to `0.0.0.0` and reads its port
from the `PORT` environment variable, which is what cloud hosts expect.

## Recommended: Render (free to start)

Why: $0 free web service with a public URL, HTTPS, and custom-domain
support; no credit card required to start. The trade-off is that free
services spin down after about 15 minutes without traffic and take about
a minute to wake. Paid always-on instances start around $7/month.

This folder already contains `render.yaml`, so deployment is:

1. Put this folder in a GitHub repository (for example `cyberfinger-ai`).
2. Create a Render account and connect GitHub.
3. In Render, choose **New -> Blueprint** and select the repository.
   Render reads `render.yaml` and creates the free Python web service.
4. When the deploy shows **Live**, open the `onrender.com` URL and check
   `/health` returns `{"status": "ok", "service": "cyberfinger-ai"}`.
5. Later, add a custom domain in the service settings, and upgrade the
   instance if the spin-down delay matters for a public launch.

## Alternative: Railway (always-on from about $5/month)

Railway's Hobby plan is $5/month including $5 of metered usage, with
always-on services and custom domains. Usage beyond the included amount
is billed, so set a spending cap. It also deploys from a GitHub repo;
use start command `python app.py`.

## Alternative: PythonAnywhere

PythonAnywhere has a free Beginner account with one web app at
`your-username.pythonanywhere.com`, but its regular web apps are WSGI,
so Cyberfinger would need a small WSGI/Flask adapter first. Free apps
also expire after a month unless renewed, and custom domains need the
$10/month Developer plan.

## Before announcing publicly

- Test the live URL on a phone.
- Run a few real claims through the loop.
- Decide on the public name/domain spelling: "Cyberfinger AI".
- Prepare the Facebook/Meta launch post under Keven Griggs' name.
