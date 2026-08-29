# RealTimeData.ai — Brand Kit (minimal luxe)

Refined from the existing HeyGen coastal kit. Deep ocean + cream, hairline Montserrat caps with
wide tracking, a single gold accent. Electric aqua is reserved for motion/CTA only.

## Palette
| Role | Hex | Use |
|------|-----|-----|
| Ocean Deep | `#0E2A38` | primary background / authority |
| Sand Gold | `#C8AF85` | **the** accent — underline, ·AI, node, CTA text |
| Cream | `#F6F2EE` | text/logo on dark |
| Sage | `#A6B199` | secondary / muted detail |
| Electric Aqua | `#3AD9B7` | motion + CTA pop ONLY (lower-thirds, button) |

HeyGen brand-kit colors field (paste in this order): `#0E2A38, #C8AF85, #F6F2EE, #A6B199, #3AD9B7`

## Typography
- **Display / wordmark:** Montserrat — Thin (headlines), Light (sub), wide letter-spacing.
- **Body:** Montserrat Regular / Medium.
- **Optional luxe serif accent:** Cormorant Garamond Light (pull-quotes only).
(Both installed locally at `~/.local/share/fonts/`.)

## Assets (`brand/assets/`)
| File | Use |
|------|-----|
| `rtd-logo-cream-transparent.png` | logo for dark backgrounds (transparent, 1886×306) — **HeyGen logo upload** |
| `rtd-logo-ocean-transparent.png` | logo for light backgrounds (transparent) |
| `rtd-logo-on-ocean.png` | full lockup on ocean (2400×800) |
| `rtd-logo-on-cream.png` | full lockup on cream |
| `rtd-avatar-1000.png` | square channel/profile mark (1000×1000) |

Regenerate any asset: `clinic-dataviz/.venv/bin/manim -s -t -r 2400,800 brand/logo.py <Scene> --media_dir brand/out`

## Uploaded to HeyGen asset library (2026-06-14, via `POST upload.heygen.com/v1/asset`)
| Asset | HeyGen asset id | URL |
|-------|-----------------|-----|
| logo cream (transparent) | `fadc344ce138421390f101e7da8c6cd5` | https://resource2.heygen.ai/image/fadc344ce138421390f101e7da8c6cd5/original.png |
| avatar mark (1000²) | `0a6860d783ff46a3a2ae7a8e139f9af7` | https://resource2.heygen.ai/image/0a6860d783ff46a3a2ae7a8e139f9af7/original.png |
| logo ocean (transparent) | `b6a21e04e9ad491f8a916729b6d612ef` | https://resource2.heygen.ai/image/b6a21e04e9ad491f8a916729b6d612ef/original.png |
| lockup on ocean | `76930a65581740e7b8446f9c1e9275a3` | https://resource2.heygen.ai/image/76930a65581740e7b8446f9c1e9275a3/original.png |

These now appear under **Uploads** in the HeyGen editor/asset picker. The brand *kit* still has to be assembled in the UI (next section) — but the logo is already on the account.

## Adding it to HeyGen (UI only — the API is read-only for brand kits)
1. HeyGen → **Settings → Brand Kit** → open "New Brand Kit" (id `77338e576de543bd9f38bfd0a6f3a5db`) or **+ Add Brand Kit**.
2. **Name:** `RealTimeData.ai`
3. **Logo:** upload `brand/assets/rtd-logo-cream-transparent.png`.
4. **Colors:** add the five hex values above (gold `#C8AF85` as primary).
5. **Fonts:** set Montserrat (upload the TTFs from `~/.local/share/fonts/montserrat/` if not offered).
6. Save → select this kit when generating videos.

> Verified 2026-06-14: `POST /v3/brand-kits` → 405 (Allow: GET). Brand kits cannot be created via API; only listed/read. Avatar "Travis Dayton" + matching voice already exist on the account.
