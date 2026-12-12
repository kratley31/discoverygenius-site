# discoverygenius.com

The law-oriented Mac apps (Discovery Genius PRO, ExhibitStamper Pro, Trial Notebook, NoteSync), served by
GitHub Pages at discoverygenius.com.

App facts come from sottoapps.com's `tools/mac_apps.json` (repo kratley31/KRsRepo), the single source of truth:

    python3 tools/build.py --sync ../KRsRepo/tools/mac_apps.json   # copy the four apps' facts, then build
    python3 tools/build.py                                          # rebuild from data/ only

Brand and bundle text: `data/site.json`. Styles: `assets/site.css`. Edit those, not the HTML.
Downloads, update checks and checkout links stay on sottoapps.com / GitHub / Polar.
