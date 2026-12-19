# Court of Code — version 2 setup

The generated art is original novel-character-inspired art, not official illustrations. The GIFs are repo-local and contain no scripts. GitHub READMEs support clicking anchors, repository links and expandable details; arbitrary JavaScript or click-to-fire animation is not supported. The arrow animation plays automatically.

1. Back up your existing README. Extract the new ZIP.
2. In your profile repository (srushtisaner06-ops/srushtisaner06-ops), update README.md and add or replace the entire `assets/` directory and `scripts/` directory. Keep the subdirectory `assets/generated/` intact. Do not upload the containing ZIP/folder itself as a single project directory.
3. Replace your old `.github/workflows/snake.yml` with the new one at the same exact path. If using GitHub's browser upload, make sure the hidden `.github` folder is included, or create the workflow by its exact path using Add file → Create new file. The workflow replaces the prior output-branch method; you do not need to delete the output branch.
4. The artwork, arrow GIF, typing GIF and local card designs appear immediately after files are committed. The cards and snake initially show an explicitly labeled awaiting-sync state. Go to Settings → Actions → General and ensure Actions are enabled and the workflow may write repository contents. No separate PAT is required for public-accessible data in the usual setup.
5. In Actions, select **Refresh the Royal Archive** → **Run workflow** on your default branch. Wait for the job to finish. It will update `assets/generated/chronicles.svg`, `languages.svg`, `activity.svg`, `treasury.svg` and `serpent.svg` and push those files to the default branch. The job runs approximately once a day thereafter. GitHub may delay or disable scheduled runs on inactive repositories.
6. Check your profile. If a workflow step fails, expand its log; any previously committed assets remain visible. If a push is rejected, verify Actions write permission and check branch protection. If an image shows a broken icon, check that the exact file path exists on the same default branch (capitalization matters).
7. Restore your existing LinkedIn/email links in Royal Correspondence. Add the real Blood Traceability repository URL, technology stack and features in its dossier; the new README intentionally does not invent them. Check the project links from the previous README, especially if repo names have changed. The visitor-count badge is the sole third-party rendered image; it is approximate and may occasionally fail. If it does, remove its img tag without affecting the rest.

## Git commands (alternative)

Clone the real profile repository, copy the contents of the extracted ZIP into the clone (including `.github/`), and commit:

```bash
git add README.md assets scripts .github/workflows/snake.yml
git commit -m "Bring Elfhame to the Court of Code"
git push
```

Then perform steps 4–7 above. Everything other than the visitor badge uses relative paths and does not depend on external Vercel card services.

The custom treasury milestones are not official GitHub achievements. Yearly activity covers public/accessible contributions available to the workflow token; private contributions may be incomplete. Languages count the primary language of each owned public non-fork repository, not the number of lines of code.

Optional: regenerate the local GIFs from source with `python scripts/generate_decor.py` (requires Pillow and local fonts); the supplied GIFs are ready as-is.
