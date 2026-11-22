# Artwork scraping

This build uses the Flip's ButterflyOS developer-account integration with
ScreenScraper. Private release credentials live in ignored
`.config/screenscraper.json` files and generate an obfuscated build header; they
are not committed. Like any client-side credential, the compiled data can still
be extracted from a binary. Builds without that private file retain the
RetroArch Thumbnails provider as their default fallback.

Release defaults match the Flip:

- ScreenScraper provider when release credentials are available.
- 2D box art as the main image.
- No separate thumbnail or logo source selected.
- Video downloads off by default.

Users can change these in Scraper settings. A personal account can be created at
https://www.screenscraper.fr/ and entered on the device. It is separate from the
application's developer account. No personal account is bundled with an image.
The inspected Flip test device had no saved personal ScreenScraper user/password;
its provider and default artwork choices were copied to the RG DS test device.

The developer credentials were validated with one read-only systems-list request
(HTTP 200, parsed system entries). The frontend compiled with both providers.
A real game scrape from the device remains a useful live check.
