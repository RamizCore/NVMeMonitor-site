# NVMe Monitor website

Static source for nvmemonitor.app. The site provides an overview, compatibility and support information, the privacy policy, and a downloadable press kit.

## Local preview

Run `node build.mjs` after editing the site templates or a catalog in `i18n/`. The build validates all 17 catalogs and refreshes the four pages per language and the multilingual sitemap. Commit the regenerated files in `public/` along with their source.

Run `python3 -m http.server --directory public 8000` and open http://localhost:8000. English is at the root. The other languages have their own URL prefixes, including right-to-left Arabic.

Appearance and temperature-unit choices are stored in the visitor’s browser. The Celsius and Fahrenheit previews show the same sample reading rendered by the native app.

The on-device summary section and its support topic are left out for the locales in `withoutOnDeviceSummary` in `build.mjs`. Apple Intelligence is not offered in mainland China, so the Simplified Chinese pages never mention it.

## App images

The images of the app on the home page are cropped from the app’s own render tests, in every language, light and dark. Export the attachments of `PopoverRenders`, `SettingsRenders` and `WidgetRenders` for a language into one folder, with the widget files prefixed by the language and the Fahrenheit popover saved as `<lang>-collapsed-<appearance>-f.png`. Then run:

```sh
python3 tools/app-renders.py /path/to/renders
node build.mjs
```

The tool needs Pillow and `cwebp`. It writes `public/assets/app/<locale>/` and the image sizes in `app-renders.json`, which the build reads. A locale without its own set uses the English images.

To preview the published layout outside the checkout, run

```sh
NVME_PREVIEW_DIR="$PWD/../site-preview" node build.mjs
python3 -m http.server --bind 127.0.0.1 --directory ../site-preview 8741
```

Open http://127.0.0.1:8741 to view the isolated preview.

## Hosting

Connect this repository’s `main` branch in Cloudflare Pages. Use the `public` output directory with no build command. Attach `nvmemonitor.app` as a custom domain. The public support address is configured through the domain’s mail provider.

The Search Console domain property should use DNS ownership verification. Submit `https://nvmemonitor.app/sitemap.xml` once verification completes.

## Mac App Store release

The build uses the official black Mac App Store download badges in `public/assets/badges/`. Each page links to NVMe Monitor’s product page. Arabic and Hindi use the English artwork with translated alternative text. To refresh the artwork from another directory, set `NVME_APPLE_BADGES_DIR` to a directory of original Apple SVGs named `badge-mac-black-<locale>.svg` and run `node build.mjs`.
