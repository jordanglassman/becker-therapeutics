# Becker Pipeline

A static, public research site with clickable drug names, developer links, trial identifiers, and claim-level citations.

## Preview

Open `index.html` in a browser. The website is a standalone file with its catalog embedded and requires no server, account, build packages, or API keys.

## Publish

**GitHub Pages:** Create a public repository and upload `index.html` to the repository root. In repository **Settings → Pages**, choose **Deploy from a branch**, select `main`, and use `/ (root)`. The published site will appear at `https://YOUR_USERNAME.github.io/REPOSITORY/`.

**Cloudflare Pages / Netlify:** Upload `index.html` using their static-site deployment workflows.

This package does not publish automatically or include a domain.

## Update the research

1. Edit `catalog.json`. Each program has a source-linked developer, evidence category, status, phase, tissue focus, and an array of sourced claims.
2. Add sources to the top-level `sources` object. Source identifiers are used by both program rows and news updates.
3. Update the `updated` date and append only material, nonduplicated clinical, regulatory, research-publication or sponsor developments that actually occurred or were announced within the preceding 30 days to `updates`. This is the single public “What’s New” feed, sorted newest first. Use the actual event or announcement date. Keep historical research additions, corrected entries, trial identifier additions, and other editorial revisions in the therapy records and internal `siteChanges` metadata only. Exception: a newly identified, materially significant current or planned Becker-specific clinical opportunity may be highlighted once using its first public inclusion date and the title label “newly identified”; state the actual registry or announcement date and verified recruitment status directly, without suggesting a new announcement. Do not use this exception for completed historical studies or routine catalog additions. Public copy must describe the clinical facts and evidence directly. Never include internal editorial workflow metadata or self-referential wording (e.g., “Identified during the January 1 review,” “added this week,” search runs, PRs, commits, or catalog edits). Keep that information in internal `siteChanges` and PR notes; retain the patient-facing last-verified and trial-status fields. Preserve genuine earlier news events in the archive as they age. Each card must cover a single therapy (one change or multiple changes to that same therapy). Set its `therapyId` to the corresponding `drugs[].id` and use only source keys present in that therapy’s `refs`. The builder validates these relationships; the card links to the matching pipeline row or mobile card. Do not repeat events in a weekly revision-summary card or publish technical website changes in this feed.
4. Maintain `patientFocus` on each research review: `reviewedOn` is the verification date; `watch` contains up to six distinct therapies with why they matter and the next meaningful development; `milestones` contains source-supported timing windows, an ISO end date or null, and kind estimate/plan; `trials` contains only verified opportunities with category becker-recruiting, becker-planned, or related-dmd, registry ID (unless an unregistered confirmed planned Becker trial), status, eligibility, locations and checkedOn. All entries link one therapy and use its own refs. Never infer Becker enrollment from Duchenne research, a designation or a conditional sponsor statement. Keep development momentum separate from relevance, never as a prediction of efficacy. Give each public news item whyBecker and unknown strings. Remove fulfilled/cancelled milestones, verify expired estimates, and update trial recruiting status and eligibility on each review.
5. Run `python3 build.py` to validate source coverage and rebuild `index.html`.
6. Review the changes against original sources before publishing the updated HTML.

The weekly research task uses the connected GitHub API to read and update a dedicated `review/` branch. No direct GitHub network access from the task’s Python sandbox is required. The connector may serialize the catalog into the existing template, after confirming byte-for-byte equivalence with the current generated file. The `Validate tracker` GitHub Actions workflow independently runs the original `python3 build.py` on the review branch and rejects any difference in committed `index.html`. Open a draft PR only after the build passes, report its validation status, and leave publication to human review. The workflow uses read-only permissions and does not publish or merge. Record each actual substantive research-catalog revision in `siteChanges` as internal audit metadata; this array is not rendered on the homepage. Do not reintroduce a separate public revision feed or GitHub revision links.

## Definitions

- **Clinical studies involving Becker:** at least one clinical study includes or has included participants with Becker. Does not establish efficacy.
- **Becker development interest or designation:** FDA orphan designation for Becker, or sponsor identification of Becker as a potential indication or development target. Does not establish Becker enrollment.
- **Duchenne research with potential Becker relevance:** research in Duchenne on a potentially shared disease mechanism, with no Becker clinical study or explicit Becker development interest or designation identified in the cited sources.

The catalog includes completed and discontinued programs to preserve negative findings. It excludes DMD-specific microdystrophin replacement and most exon-skipping products.

**Development momentum** is a separate per-therapy field: active, awaiting, prospective, completed, historical, setback, discontinued, or unconfirmed. These are descriptive research states, not comparative scores or treatment recommendations.

## Evidence assessment and news interpretation

Each `drugs[].evidenceAssessment` contains one or more source-linked assessments of distinct studies or reported bodies of evidence. Each entry contains `types` (one or more of function, clinical, biomarker, safety, preclinical, unreported), `population` (actual disease cohort; distinguish Becker, Duchenne, and mixed cohorts), `design` (study design and sample size/duration where available), `status` (signal, negative, mixed, uncertain, no-result, safety-only, preclinical), `finding`, `limits`, and `refs` present in that therapy's source list. Unreported and preclinical are exclusive types and must have corresponding no-result or preclinical status. Do not label planned endpoints as actual results; label a reported signal as such, not as demonstrated efficacy. Never infer a Becker-specific effect from Duchenne or pooled data. State the primary endpoint, control group, sample size, effect magnitude, confidence intervals and statistical significance if reliably reported and relevant, distinguishing prespecified from exploratory analyses. Explain clinical meaningfulness separately from statistical significance. Avoid numeric evidence scores or therapeutic rankings. No new source is required for a transparent interpretation of an existing verified claim, but do not invent facts not supported by cited documents.

Each `updates[]` contains `newsType` (trial-progress, trial-design, corporate, regulatory, clinical-results, development-plan, research-publication, safety-update) and `interpretation` (concise independent assessment of the actual announcement, source type, study limitations, and what can and cannot be concluded). For nonclinical developments explain why funding, design changes, registrations, designation, or first dosing are not efficacy results. For trial results distinguish primary endpoint from secondary/subgroup/exploratory outcomes, negative from inconclusive results, and event announcements from published peer-reviewed evidence. Cite supporting docs via the update's refs. Do not create public news entries for newly added historical evidence assessments or editorial revisions.

## Source integrity

The builder verifies that every displayed research claim and news item has at least one citation key and that each source has an HTTPS URL. It cannot determine whether the claims are scientifically correct or whether source content changes after verification. Verify source material manually before each publication.

Clinical-trial information originates from sponsor-submitted registries; trial status can lag public announcements. This is a curated snapshot dated November 14, 2026, not medical advice or a complete treatment registry.
