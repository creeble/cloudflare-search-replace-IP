# cloudflare-search-replace-IP

This uses the Cloudflare API to find all the zones in your account,
then replace an A or AAAA record with a new value.

-n is dry-run mode.

Make sure to set your Cloudflare "edit DNS"-capable API key
environment variable (CLOUDFLARE_API_TOKEN=xxxxx) before running.
