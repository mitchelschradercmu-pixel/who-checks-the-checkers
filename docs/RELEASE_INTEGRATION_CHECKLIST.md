# WCTC local integration and release checklist

This is a review gate, not release authorization. Resolve each item with the researcher and retain evidence before creating any public release artifact.

- [ ] Confirm the permitted data-release scope, canonical data availability, and exclusion of blocked/private source material.
- [ ] Verify every released data file against an approved provenance manifest; preserve original rows and parse failures without source substitution.
- [ ] Review provider/model terms for redistribution of generated outputs and obtain a researcher decision on dataset licensing.
- [ ] Resolve license mapping, copyright attribution, and third-party material review; do not infer a final license from the current `LICENSE` text.
- [ ] Verify author names, ORCIDs/affiliations as applicable, repository version/tag, release date, DOI, and preferred citation before finalizing `CITATION.cff`.
- [ ] Preserve the preregistration tag and bytes; publish deviations separately and reconcile every described deviation with accepted evidence.
- [ ] Complete privacy/secret screening for credentials, `.env`, private logs, chat exports, machine-local paths, unreviewed binaries, and private qualitative coding materials.
- [ ] Confirm no excluded or blocked files are present in the release tree; `.gitignore` is not a security boundary and `git add -f` can bypass it.
- [x] Complete SPSS 29 runtime and independent numerical reconciliation for V4.1, with documented qualifications (three exploratory regressions retained; three withheld for separation). This does not authorize release of the analytical source or outputs.
- [x] Complete independent V4.1 analytical verification on the controlled local candidate and preserve its evidence. [ ] Reverify portability, licensing and exact source identities before any repository inclusion.
- [ ] Reconcile the accepted data dictionary with the actual V4 CSV headers, SPSS import variables, missingness, widths, and value labels.
- [ ] Confirm researcher approval of cohort and analytical decisions without presenting this repository-preparation work as empirical inference.
- [ ] Re-run the release inventory/secret scan after all staging changes and require zero blocked entries and zero unresolved high-risk findings.
- [ ] Obtain explicit researcher release approval; no merge, publication, release tag, or data transfer is authorized by this checklist.