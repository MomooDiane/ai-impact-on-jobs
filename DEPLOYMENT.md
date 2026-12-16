# Dashboard deployment

## Streamlit Community Cloud configuration

| Setting | Value |
| --- | --- |
| Repository | `MomooDiane/ai-impact-on-jobs` |
| Branch | `main` |
| Main file path | `ai_jobs_dashboard/app.py` |
| Python | `3.12` |
| Dependency file | `ai_jobs_dashboard/requirements.txt` (root requirements also references it) |
| Secrets | None |

Hosted URL: **https://ai-impact-on-jobs-momoodiane.streamlit.app/**

**Status: live and public.** Deployed from `main` using Python 3.12.16. The repository is also public. Streamlit's Share dialog was checked and “Make this app public” is enabled; teammates can use the hosted link without a repository invitation.

Verified on 15 December 2026:

- The hosted Overview loads its charts and the expected full-file findings.
- Country=Canada returns 285 profiles and warns about small occupation groups.
- The feature-importance view displays the nine classification features below −1 accuracy percentage point.
- Canada plus a Python search returns 76 profiles; the downloaded CSV contains exactly those 76 rows and six selected columns.
- Pinned dependencies installed successfully in the cloud. A separate fresh local Python 3.12 environment also installed them and passed all 10 automated checks.

Compact-layout update verified locally on 16 December 2026:

- Blue theme, a thin DAMG6105 course banner, five native tabs, and eight Overview cards.
- Desktop checks at 1085 × 848 with the filter drawer open: the Overview and default Skills, Evidence, and Data views require little or no vertical scrolling. Profiles uses compact controls and eight groups per chart.
- At 403 px width, cards wrap into two columns without clipping or horizontal page overflow.
- All 11 automated checks pass, including compact subviews, pagination, complete source tables, and filter persistence.

Financial Light design update: navy palette, bundled Inter font files with static serving, bordered Overview panels, and a Metric guide popover. The existing 11 analytical and interaction checks pass. Theme and font attribution are bundled in the dashboard directory.

## Deploy

1. Sign in to [Streamlit Community Cloud](https://share.streamlit.io/).
2. Connect the GitHub account containing this repository. If the repository is private, Streamlit must be authorized to read it.
3. Select **Create app** and enter the repository, branch, and main file path above.
4. In **Advanced settings**, select Python **3.12**. No secrets are required.
5. Deploy and check the build logs. Open the resulting `streamlit.app` URL and verify Overview, profile filters, model views, and a CSV export.

Streamlit installs dependencies and runs the Python server; GitHub Pages cannot execute this application. Root `.streamlit/config.toml` ensures the theme loads when the repository root is the cloud working directory.

## Share with teammates

A deployment from a private GitHub repository is private by default. Repository access and dashboard-viewing access are separate:

- For a shareable dashboard link, change the app's **Settings → Sharing** to public after confirming the intended audience. The GitHub repository can stay private.
- For restricted access, keep the app private and add the teammates' email addresses to its viewer list. Streamlit sends an invitation when you add a viewer; do this only for the teammates you intend to invite.
- To collaborate on code or clone a private repository, invite teammates through the GitHub repository's **Settings → Collaborators**. A Streamlit viewer invitation does not grant source-code access.

## Update or troubleshoot

Push changes to `main`; Streamlit redeploys from the linked repository. Check the deployed commit and app logs after updates. If dependency installation fails, inspect its first error and verify Python 3.12 plus the committed requirements. The dashboard does not need the saved joblib artifact at runtime.

To reproduce a problem locally, follow the root README and run the tests from `ai_jobs_dashboard/`. Keep credentials out of Git; `.streamlit/secrets.toml` and `.env` files are ignored.

Official references: [deploy an app](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy), [sharing and privacy](https://docs.streamlit.io/deploy/streamlit-community-cloud/share-your-app).
