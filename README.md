# Poonam Traders website

Industrial scrap buyer website for Poonam Traders, Udhna, Surat.
Content is edited in **Pages CMS**. Every save rebuilds and redeploys the site through GitHub Actions.

## How it works

```
content/            All text, rates, blog posts and settings (edited in Pages CMS)
  settings.json     Phone, address, hours, GSTIN, domain, GA4 ID, Search Console code
  rates.json        Scrap rate table
  market.json       LME reference prices (filled automatically every morning)
  home.json         Home page text and FAQs
  materials.json    Material pages, grades, FAQs
  locations.json    City pages
  industries.json   Industries
  about.json        Who we are, leadership, values, story
  process.json      Promises and lifting steps
  posts/*.md        Blog articles
assets/             CSS, JS, logo, images
assets/uploads/     Images uploaded from Pages CMS
build/build.py      Turns content/ into the HTML site in _site/
build/fetch_prices.py  Fetches LME prices for market.json
.pages.yml          Pages CMS configuration
.github/workflows/deploy.yml  Builds on every save and every morning at 09:00 IST
```

## One time setup

1. **Upload this repo.** Unzip, then in GitHub use Add file > Upload files and drag in everything inside the folder, including the hidden `.github` folder and the `.pages.yml` and `.gitignore` files. Commit.
2. **Switch Pages to Actions.** Settings > Pages > Build and deployment > Source: **GitHub Actions**.
3. **Run the first build.** Actions tab > "Build and deploy site" > Run workflow. The site goes live in about a minute.
4. **Connect Pages CMS.** Go to https://app.pagescms.org, sign in with GitHub, install the Pages CMS GitHub app on this repository, then open the project. Every section in `.pages.yml` shows up in the sidebar.
5. **Live LME prices (optional).** Create a free key at https://metals-api.com, then in GitHub go to Settings > Secrets and variables > Actions > New repository secret, name `METALS_API_KEY`, paste the key. Prices refresh every morning, or when you click "Rebuild site and refresh LME prices" in Pages CMS.

The old HTML files at the top of the repo from the first upload are no longer used once step 2 is done. You can delete them.

## Daily use

- Change rates: Pages CMS > Scrap rates > edit rows > Save. The site updates in about a minute.
- New article: Pages CMS > Blog posts > Add entry > fill title, description, date, article > Save.
- Change phone or address: Pages CMS > Business details and SEO.
- Add Google Analytics or Search Console: paste the IDs in Business details and SEO > Save.

## SEO titles, meta descriptions and schema

Every page can be tuned from Pages CMS without touching code. Leave a field empty to keep the automatic version.

- Home, What we buy, Scrap rates, Service areas, Industries, Who we are, Contact, Blog, Brand: **Page SEO and schema**
- Each material page (Ferrous scrap, Plant dismantling and so on): **Materials we buy**, inside the material
- Each city page: **City pages**, inside the city
- Each blog post: inside the post

Fields: SEO title, meta description, H1 and intro (hub pages), social share image, Hide from Google (noindex, also removes the page from the sitemap), and Extra schema markup.

Extra schema markup takes JSON-LD and is added on top of the automatic schema (LocalBusiness, BreadcrumbList, FAQPage, Article, OfferCatalog). You can paste a full `<script type="application/ld+json">` block, a single JSON object, or a list of objects. If the JSON has a mistake, that page simply skips it and the build log shows a warning, so the site never breaks. Test schema at https://validator.schema.org before saving.

## Build locally (optional)

```
pip install -r build/requirements.txt
python build/build.py
```
Output goes to `_site/`.

## Advanced CMS: page builder, schema builder, menus

All of this is in Pages CMS (app.pagescms.org). Every save rebuilds the site in about a minute.

**Custom pages (page builder).** Create a page, give it a title and a URL (for example `scrap-buyer-hazira` becomes `/scrap-buyer-hazira/`), then add sections with the + button and drag them into order. Section types: Text, Image and text, Cards, Numbered steps, FAQ, Materials we buy, Service areas map, Quote form, Green call to action band, Custom HTML. Each page gets one H1 (the title), breadcrumbs, breadcrumb schema, a sitemap entry and FAQ schema when it has an FAQ section. Tick Draft to keep a page offline. A URL that the site already uses is skipped with a warning in the build log.

**Schema builder.** Every page type (Page SEO and schema, materials, city pages, blog posts, custom pages) has a "Schema builder" field. Pick a type and fill the form: FAQ, How to, Service, Article, Video, Page type, or Custom JSON-LD for anything else. It is added on top of the automatic schema. An FAQ block is skipped on pages that already show an FAQ section, so Google never sees two FAQ blocks. Incomplete blocks are skipped with a warning instead of breaking the site.

**Menu and footer.** Edit the header menu (items with columns become dropdowns), the header button, the footer text, the footer columns and the copyright line. A link row can also be an automatic list: cities, materials, latest posts or custom pages, which update by themselves.
