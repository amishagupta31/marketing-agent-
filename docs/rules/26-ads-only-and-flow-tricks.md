# Ads-only creatives, the real logo, and Flow tricks (Sharad, 11 Dec 2026)

## 1. Ads-only content lives in Extras
Some work is made only to run as Meta ads. The first one was the Nepal micro silica Click-to-WhatsApp campaign (`campaigns/nepal-microsilica/`).
- **Never post it on the GoMax page.** Give it `adsOnly: true` on the post doc. The Control Room then shows it only under Content → **Extras · ads**, and keeps it off the Calendar and the Inbox counts.
- Use the id pattern `ads-<campaign>-<item>` and series "Ads · <campaign>".
- Each campaign keeps its brief, files, script, ad text and open questions in `campaigns/<name>/README.md`.

## 2. Always use the real GoMax logo
- The real logo files are `assets/logo_navy.png` and `assets/logo_coral.png`, also in Drive ("GoMax logo - navy.png", "GoMax logo - coral with tagline.png"). On dark designs, make a white version from the navy file's alpha channel.
- **Show Sharad the logo options and get his approval before using one.** For the Nepal ads he chose white, without tagline. Make the logo big and readable (about 400 px wide on a 1080 canvas).
- AI-generated bags print a fake "GOMAX INDUSTRIES" in block letters. Swap it for the real logo on the bag with `campaigns/nepal-microsilica/scripts/relogo.py`: mask the navy ink, inpaint, then multiply-blend the navy logo. This works on stills, and on a fixed-camera video frame by frame (`hook_relogo.py` tracks small camera moves). Don't do it on bags that move in someone's hands: it looks fake there, so regenerate those bags instead.

## 3. WhatsApp number for ads
Nepal ads use **+91 92158 44406** only (Sharad removed 92158 44410 from them). Ask which number before each new ad campaign.

## 4. Google Flow, practical
- Images (Nano Banana 3) cost 0 credits. Video costs credits (Veo 3.1 Lite: 10, Omni 1.2 Flash: 8), and the account ran out on 11 Dec. Quote the cost and ask before any video.
- A strong recipe: generate the bag image first ("industrial sack with powder burst" on a concrete plinth, dark wall). Then use it as the **ingredient** for every scene so the bag stays the same across scenes.
- **Downloading from Flow in the built-in browser:** the Download button may save nothing. Run JS in the page instead:
  1. Open the item (`/project/<id>/edit/<itemId>`).
  2. Read `document.querySelector('video').currentSrc` (a signed `flow-content.google` URL). For images, take the `/asb/...` URL and change the size suffix to `=s0`.
  3. `fetch()` it into a blob, then click an `<a download>` built from it. The file lands in `~/Downloads`.
  4. Stage it from there.
- The cloud browser gets "unusual activity" blocks on Flow. Use the built-in browser on the Mac.
