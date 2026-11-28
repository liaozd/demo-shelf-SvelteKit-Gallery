# Security policy

## Supported versions

Security fixes are provided for the latest released version of Frame. Because this project is a static-site demo with no backend service, the main risks are dependency vulnerabilities, unsafe deployment configuration, and misuse of untrusted image files.

| Version | Supported |
| --- | --- |
| Latest release | Yes |
| Older releases | No |

## Reporting a vulnerability

Please report security issues privately through GitHub's private vulnerability reporting:

<https://github.com/liaozd/demo-shelf-SvelteKit-Gallery/security/advisories/new>

Include the affected version, a description of the issue, reproduction steps, and the potential impact. Do not open a public issue for an unpatched vulnerability.

## Security considerations

- Keep Node.js dependencies current and review `npm audit` output before releases.
- Keep the Python base image and Pillow dependency updated in environments that process untrusted uploads.
- Treat source photographs as untrusted input if you extend the generator into a public upload workflow.
- Serve the site over HTTPS in production.
- Keep the included Nginx security headers when adapting the configuration.
- Do not commit `.env` files, credentials, private photos, or local gallery state.

## Disclosure

After a fix is available, the issue can be disclosed publicly. Credit is appreciated but not required.
