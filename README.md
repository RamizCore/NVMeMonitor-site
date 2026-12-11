# NVMe Monitor website

Static source for nvmemonitor.app. The site provides an overview, compatibility and support information, the privacy policy, and a downloadable press kit.

## Local preview

Run `node build.mjs` after editing the site templates or a catalog in `i18n/`. The build validates all 17 catalogs and refreshes the four pages per language and the multilingual sitemap. Commit the regenerated files in `public/` along with their source.

Run `python3 -m http.server --directory public 8000` and open http://localhost:8000. English is at the root. The other languages have their own URL prefixes, including right-to-left Arabic.

Appearance and temperature-unit choices are stored in the visitor’s browser. The Celsius and Fahrenheit previews show the same measurement rendered by the native app with neutral drive identification.

To build a separate local preview, set an output directory outside this checkout.

```sh
NVME_PREVIEW_DIR="$PWD/../workbench-preview" node build.mjs
python3 -m http.server --bind 127.0.0.1 --directory ../workbench-preview 8741
```

Open http://127.0.0.1:8741 to view the isolated preview.

## Hosting

Connect this repository’s `main` branch in Cloudflare Pages. Use the `public` output directory with no build command. Attach `nvmemonitor.app` as a custom domain. The public support address is configured through the domain’s mail provider.

The Search Console domain property should use DNS ownership verification. Submit `https://nvmemonitor.app/sitemap.xml` once verification completes.

## Mac App Store release

The build uses the official black Mac App Store download badges in `public/assets/badges/`. Each page links to NVMe Monitor’s product page. Arabic and Hindi use the English artwork with translated alternative text. To refresh the artwork from another directory, set `NVME_APPLE_BADGES_DIR` to a directory of original Apple SVGs named `badge-mac-black-<locale>.svg` and run `node build.mjs`.
