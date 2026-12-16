#!/bin/sh
# Run by each devcontainer's postAttachCommand, each time an editor attaches: inside the `web` container for a visitor,
# inside `devbox` for the maintainer configuration. It waits for the site to answer on port 8000 and prints its
# forwarded address. It runs no boot and changes nothing (req-rampart-20x-playground-codespaces-14).
echo 'Starting the 20x Playground. A new Codespace takes about eight minutes. This terminal prints the link when the site is ready.'
echo 'You can also open the Ports panel and choose the globe icon beside "Rampart 20x Playground".'
# Ready means the site answers without an error status (--fail): it answers a signed-out request with a redirect to the
# sign-in page, and binds port 8000 only after the boot has finished. The limit is a wall-clock deadline, so stalled
# requests cannot stretch it.
#
# The address comes from the identity file postStartCommand writes: a prebuilt Codespace's container was created
# before the Codespace had a name, so its environment holds an empty CODESPACE_NAME
# (Issue# 197 - rampart-20x-playground-tap). The environment is used only when the file does not hold the key.
identity="${TAP_CODESPACE_IDENTITY:-/run/tap-codespace-identity.env}"
_key() { sed -n "s/^$1=\(.*\)\$/\1/p" "$identity" 2>/dev/null | tail -1; }
_address() {
    name="$(_key CODESPACE_NAME)"
    domain="$(_key GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN)"
    [ -n "$name" ] || name="${CODESPACE_NAME:-}"
    [ -n "$domain" ] || domain="${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN:-}"
}
# In `web` the site is local. In `devbox` it is another container, named by TAP_SITE_PROBE_URL, and it refuses a Host
# it does not know with 400 (seen 2026-12-15 from a devbox: `http://web:8000/` answered 400, and 302 with the
# forwarded Host), so that probe names the forwarded address as its Host.
_probe() {
    if [ -z "${TAP_SITE_PROBE_URL:-}" ]; then
        curl -s -f -o /dev/null --max-time 3 http://127.0.0.1:8000/
        return
    fi
    _address
    curl -s -f -o /dev/null --max-time 3 -H "Host: $name-8000.$domain" "$TAP_SITE_PROBE_URL"
}
deadline=$(($(date +%s) + 1200))
ready=0
while [ "$(date +%s)" -lt "$deadline" ]; do
    if _probe; then
        ready=1
        break
    fi
    sleep 5
done
# Read after the wait, since the identity file can be written while this waits.
_address
echo
if [ "$ready" -eq 1 ]; then
    if [ -n "$name" ] && [ -n "$domain" ]; then
        echo "The 20x Playground is ready: https://$name-8000.$domain"
    else
        echo 'The 20x Playground is ready: open the Ports panel and choose the globe icon beside "Rampart 20x Playground".'
    fi
    echo 'Sign in with the GitHub account that opened this Codespace: choose "Get my code" and enter the code on GitHub.'
    echo 'When GitHub says the device is connected, come back to the playground tab. It signs you in by itself.'
else
    echo 'The site did not start within 20 minutes. Please report it: https://github.com/unified-systems-com/rampart-20x-playground-tap/issues'
fi
