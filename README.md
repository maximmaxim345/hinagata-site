# Hinagata website

This repository publishes the website at `hinagata.app`. The [Hinagata repository](https://github.com/maximmaxim345/hinagata) contains the website source and the editor. The editor runs at `cad.hinagata.app`. [CADara recovery](https://maximmaxim345.github.io/cadara-recovery/) stays on its original host so the old editor can find projects in browser storage.

## Check a build

In Actions, select **Prepare or publish Hinagata** and run it from `main`. Enter the full 40-character commit SHA of a reviewed Hinagata revision containing the website, brand assets and footer links to `privacy/` and `impressum/`. Leave **Publish** unchecked. This builds the site with fictional contact details. It skips the upload and deployment.

To test locally with a checkout of the application next to this repository, use a fresh output directory.

```sh
python3 -B -m unittest discover -s ci/tests
python3 -I ci/assemble.py ../hinagata _site
python3 -I ci/impressum.py _site --preview
python3 -I ci/version_assets.py _site 1-1
```

The hosting repository supplies the English and German notices at `privacy/` and `datenschutz/`. Both link to the Impressum for the controller’s contact details. Review both translations whenever hosting, storage or session handling changes.

## Publish

Before publishing these notices, verify that the hosted editor requires approval before exchanging WebRTC addresses, stops hosting on End session and keeps relay passwords in the tab. Test a host and guest on the updated version together. An older client needs to update before it can connect. If the editor rolls back, restore matching notices too.

Set the Pages source to GitHub Actions and confirm the custom domain and HTTPS before launch. Set these repository secrets under **Settings → Secrets and variables → Actions**.

| Secret | Content |
| --- | --- |
| `IMPRESSUM_NAME` | Public name |
| `IMPRESSUM_ADDRESS` | Public address with line breaks |
| `IMPRESSUM_EMAIL` | Public contact email |
| `IMPRESSUM_DETAILS` | Optional additional text |

Use the same reviewed commit SHA as the successful check and select **Publish**. The workflow replaces the sample notice before uploading the Pages artifact. Check the home page, the lamp link, the editor link, both privacy pages and the Impressum after deployment.

Selecting **Publish** makes contact details available in the public build artifact before deployment, even if a later deployment step fails or waits for approval. They also appear on the published page. Keep them out of source files, commits, workflow inputs and logs. The Impressum asks search engines to skip indexing it. It remains accessible to anyone who follows its link.
