# Brand assets for `home-assistant/brands`

Home Assistant serves integration/device icons from the central
[`home-assistant/brands`](https://github.com/home-assistant/brands) repository
(`brands.home-assistant.io`), **not** from this integration's folder. Until the
`evse_energy` domain is added there, no icon shows in the HA UI — this is
expected and does not affect functionality.

## Files here

Generated from [`../assets/icon.svg`](../assets/icon.svg):

| File | Size | Purpose |
|------|------|---------|
| `icon.png` | 256×256 | Integration/device icon |
| `icon@2x.png` | 512×512 | Hi-DPI icon |
| `logo.png` | 256×256 | Logo (square; reuses the icon) |
| `logo@2x.png` | 512×512 | Hi-DPI logo |

## Submitting

1. Fork and clone `home-assistant/brands`.
2. Create `custom_integrations/evse_energy/`.
3. Copy `icon.png`, `icon@2x.png` (and optionally `logo.png`, `logo@2x.png`)
   into it.
4. Open a PR. After it merges, HACS and the HA UI display the icon automatically.

## Regenerating from the SVG

```sh
# macOS (QuickLook + sips), no extra deps:
qlmanage -t -s 512 -o . ../assets/icon.svg && mv icon.svg.png _src.png
sips -z 256 256 _src.png --out icon.png
sips -z 512 512 _src.png --out icon@2x.png
cp icon.png logo.png && cp icon@2x.png logo@2x.png && rm _src.png

# Or with rsvg-convert / ImageMagick on any platform:
rsvg-convert -w 256 -h 256 ../assets/icon.svg -o icon.png
rsvg-convert -w 512 -h 512 ../assets/icon.svg -o icon@2x.png
```
