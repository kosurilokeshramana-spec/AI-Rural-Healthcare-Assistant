# Sahaaya Health

A lightweight, accessible website to help people in rural communities decide on a safe next step for finding care. It includes a non-diagnostic urgent-symptom guide, a local care search that opens Google Maps only when requested, and a checklist for preparing for a health visit.

The care finder starts with Kakinada, Andhra Pradesh, and can search hospitals or clinics in other Andhra Pradesh towns and districts. A static directory groups current Google Maps suggestions into Ayurveda and general hospitals. It includes the user-provided Atharva Kerala Ayurveda location, clearly marked as not independently verified as an official or current address.

The broader project vision includes AI-assisted symptom support, a healthcare chatbot, provider discovery, appointments, emergency assistance, and blood donor search. This release is a static first step; those live services are not connected.

## Run locally

This is a static site with no build step, dependencies, backend, or API keys. Open `index.html` in a browser, or serve the project root:

```powershell
py -m http.server 8000
```

Then visit `http://localhost:8000`.

## Publish with GitHub Pages

The simplest durable public URL for this repository is GitHub Pages. The repository is public and the site needs no custom domain, API secrets, or separate hosting account.

1. Push the website files to the `kosurilokeshramana-spec-build-rural-healthcare-website` branch.
2. In the repository, open **Settings → Pages**.
3. Under **Build and deployment**, choose **Deploy from a branch**.
4. Select branch **kosurilokeshramana-spec-build-rural-healthcare-website** and folder **/(root)**, then save.
5. GitHub Pages will publish the site at `https://kosurilokeshramana-spec.github.io/AI-Rural-Healthcare-Assistant/`. The Pages settings page shows the publication status and link.

Someone with permission to administer repository settings must enable Pages. This repository configuration publishes directly from the website branch; changes on `main` alone will not update the site.

## Safety and privacy

- The symptom guide does not diagnose, recommend treatment, or replace a qualified health professional.
- If a person may be in immediate danger, contact local emergency services; do not wait for this website.
- The guide's answers are handled in the browser and are not sent to a server. The site does not save them.
- A care search is sent to Google Maps only after the visitor submits a place and follows the resulting link. The place/search terms are then shared with Google.
- Directory phone numbers are copied from Google Maps listings that showed a number. They are not independently verified and can change; confirm details before relying on them. Call links only open the visitor's phone after an explicit tap. Other providers link to Maps to check for current details or a Call option.
- The Atharva Kerala Ayurveda location is user-provided. A Maps result matched the business name and nearby area, but the address is not independently confirmed as official or current.
- No live AI, emergency dispatch, provider verification, appointment booking, or donor matching is connected.
