# Poonam Traders website

Static website for Poonam Traders, industrial scrap buyers in Udhna, Surat, serving South Gujarat.
Plain HTML, CSS and JavaScript. No build step, no framework, nothing to install.

## Folder structure

```
index.html                         Home
materials.html                     What we buy (hub)
ferrous-scrap.html ...             6 material pages
industries.html                    Industries we serve
service-areas.html                 Service areas (hub)
industrial-scrap-buyer-*.html      6 city pages
scrap-rates.html                   Scrap rates
blog.html, blog/*.html             Blog and 4 articles
who-we-are.html                    Who we are
contact.html                       Contact and quote form
404.html                           Page not found
sitemap.xml, robots.txt            SEO files
assets/style.css, assets/main.js   Styles and scripts
assets/img/                        Fallback images
assets/logo.svg, og-image.png      Logo and social share image
.nojekyll                          Tells GitHub Pages to serve files as they are
```

## Publish on GitHub Pages

1. Create a new repository on GitHub (for example `poonam-traders`).
2. Unzip this file on your computer.
3. In the repository, click **Add file > Upload files**, open the unzipped folder, select **everything inside it** and drag it in. GitHub does not unzip a .zip for you.
4. Click **Commit changes**.
5. Go to **Settings > Pages**. Under Source choose **Deploy from a branch**, branch **main**, folder **/ (root)**, then **Save**.
6. After a minute the site is live at `https://YOUR-USERNAME.github.io/poonam-traders/`.

## Custom domain (when you buy one)

1. In **Settings > Pages > Custom domain**, enter the domain, for example `www.poonamtraders.in`, and save. GitHub creates a `CNAME` file.
2. At your domain registrar, add a CNAME record: `www` pointing to `YOUR-USERNAME.github.io`.
3. Tick **Enforce HTTPS** once it becomes available.

## Before going live

- The domain `https://www.poonamtraders.in` is used in canonical tags, Open Graph tags, schema and `sitemap.xml`. If your domain is different, find and replace it in all files.
- Scrap rates on `scrap-rates.html` and the home page are sample figures. Replace them with real rates.
- Add your GSTIN and year of starting if you want them shown.
- Submit `sitemap.xml` in Google Search Console and create a Google Business Profile for the Udhna yard.
