# Theme compatibility overrides

These templates originate from PaperMod commit `154d006e0182dfc7da38008323976b02e6bfab4a` and retain the upstream MIT license in `themes/PaperMod/LICENSE`.

- `baseof.html`: replace deprecated `.Language.LanguageDirection` with `.Language.Direction`.
- `rss.xml`, `_partials/templates/opengraph.html`: replace deprecated `.Language.LanguageCode` with `.Language.Locale`.

No other template behavior is intentionally changed. Compare these files against upstream when changing the theme gitlink; remove overrides once the pinned theme contains equivalent fixes. Validate both production and draft builds, RSS language, Open Graph locale, and page direction.
