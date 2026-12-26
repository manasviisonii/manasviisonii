# Update your GitHub profile

1. Extract the ZIP and keep a backup of your previous README.
2. Open your existing public profile repository: https://github.com/manasviisonii/manasviisonii.
3. Upload README.md, the entire assets folder, the scripts folder and the hidden .github folder to the repository root. The hidden folder is required for hourly updates (on Mac, Command + Shift + . reveals hidden files in Finder). If GitHub's web upload skips it, create .github/workflows/refresh-profile.yml with Add file > Create new file and paste the workflow from the ZIP, or use Git/VS Code to copy all files.
4. Commit to your default branch. Open the Actions tab, choose Refresh GitHub Profile and click Run workflow. If repository settings prevent writes, go to Settings > Actions > General and enable the required repository workflow permissions. The workflow requests only contents: write.
5. Visit https://github.com/manasviisonii and confirm the visual design and project links.

## Automatic updates

- The workflow checks your public GitHub repositories hourly, at minute 17 in UTC, and when you run it manually. New or recently pushed public, non-fork, non-archived repositories appear in Repository Updates (up to four). Featured projects and ForgeAI are kept separate and remain hand-curated.
- Once your portfolio is deployed, add its URL to the Website field at https://github.com/settings/profile. The next successful refresh adds Portfolio to the profile's navigation automatically.
- When a public repository named Sentinel X (for example Sentinel-X or Sentinel_X) is created, the script replaces the temporary link with the correct direct repository URL. If it has a different name, edit the two matching Sentinel links in README.md manually.
- GitHub schedules can be delayed; this is periodic refresh, not true real-time. Manual runs can refresh immediately when the runner is available. Public repository schedules may be disabled after 60 days of inactivity.
- No personal access token or API key is needed. GitHub Actions provides its own repository-scoped token. The workflow looks only at public metadata and commits only when the generated content changes.
- Do not remove the PROFILE_PORTFOLIO and PROFILE_REPOS comment markers. You can edit the rest of the README freely.

The local HTML preview shows the initial state before the live GitHub workflow runs. All artwork is local and both GIFs loop. Verify the project descriptions and technical skills before publishing.
