
---
title: "Baseline Systems Notes: Publishing Without Metadata Leakage"
date: 2026-12-30
draft: false
summary: "Initial public note establishing the HTML + metadata-stripped PDF release pattern for coyoteworks.org."
pdf_url: "/pdfs/systems-notes-baseline.pdf"
---

This sample post verifies the Order 11 publishing loop before wiring the GitHub Actions deploy workflow.

## Release Format

* **Web view:** Rendered directly from Markdown into HTML and included in `/index.xml`.
* **Archive copy:** Paired with a metadata-stripped PDF at [Download scrubbed PDF]({{< param "pdf_url" >}}).
