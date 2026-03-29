# Hosting Vibe-Coded Tools on the Web

This guide explains how to take a vibe-coded tool (like Scan Cleaner) and host it on a website for anyone to use.

## Understanding What You Have

Scan Cleaner is a **single-page static web app** — one HTML file with everything embedded (HTML, CSS, JavaScript). This is the simplest type of web app to host because:

- No server-side code to run
- No database to configure
- No build step required
- No dependencies to install

All processing happens in the user's browser.

## Quick Start: GitHub Pages (Recommended)

Since your code is already on GitHub, this is the fastest free option.

### Steps

1. Make sure your main HTML file is named `index.html` in the repo root
2. Go to your GitHub repo → **Settings** → **Pages**
3. Under "Source", select **Deploy from a branch**
4. Choose branch: `main`, folder: `/ (root)`
5. Click **Save**
6. Wait 1-2 minutes — your site will be live at:
   `https://<your-username>.github.io/<repo-name>/`

### Custom Domain (Optional)

1. Buy a domain from any registrar (Namecheap, Google Domains, Cloudflare, etc.)
2. In your repo's Pages settings, enter your custom domain
3. Add a CNAME record at your DNS provider pointing to `<username>.github.io`
4. GitHub will automatically provision an HTTPS certificate

## Other Free Hosting Options

### Netlify

1. Sign up at [netlify.com](https://netlify.com) with your GitHub account
2. Click "Add new site" → "Import an existing project" → select your repo
3. Build command: *(leave blank)*
4. Publish directory: `/`
5. Click Deploy

**Drag-and-drop alternative:** Just drag your HTML file onto the Netlify dashboard — instant deploy.

### Vercel

1. Sign up at [vercel.com](https://vercel.com) with GitHub
2. Click "Import Project" → select your repo
3. Framework Preset: "Other"
4. No build settings needed
5. Deploy

### Cloudflare Pages

1. Sign up at [cloudflare.com](https://cloudflare.com)
2. Go to dashboard → Pages → "Create a project" → "Connect to Git"
3. Select your repo
4. Build command: *(leave blank)*
5. Build output directory: `/`
6. Deploy

**Best free tier** — unlimited bandwidth, global CDN, very fast.

### Surge.sh (CLI-based, instant)

```bash
npm install -g surge
cd your-project
surge
```

You'll get a `.surge.sh` URL immediately. Great for quick sharing.

## Hosting More Complex Vibe-Coded Tools

If your tool grows beyond a single HTML file, here's what to know:

### Multi-File Static Sites (HTML + CSS + JS files)

All the above hosting options work identically. Just make sure:
- Your entry point is named `index.html`
- All file paths are relative (e.g., `./styles.css`, not `/Users/you/styles.css`)

### Apps with a Build Step (React, Vue, Svelte, etc.)

If you vibe-coded a project using a framework:

1. Configure the hosting provider's build settings:
   - **Build command:** `npm run build` (or `yarn build`)
   - **Output directory:** `dist/` or `build/` (depends on framework)
2. The hosting provider runs the build on their servers and deploys the output

### Apps Needing a Backend (APIs, databases, auth)

If your tool needs server-side logic:

| Need | Free/Cheap Options |
|------|-------------------|
| API endpoints | Vercel Functions, Netlify Functions, Cloudflare Workers |
| Database | Supabase (free tier), PlanetScale, Turso |
| Authentication | Supabase Auth, Clerk, Auth0 (free tier) |
| File storage | Cloudflare R2, Supabase Storage |
| Full backend | Railway, Render, Fly.io (free/cheap tiers) |

### Apps Using AI APIs (OpenAI, Anthropic, etc.)

**Important:** Never put API keys in client-side code. Instead:
1. Create a small backend function (Vercel/Netlify serverless function)
2. Store your API key as an environment variable on the hosting platform
3. Client calls your function → your function calls the AI API

## Comparison of Free Hosting Options

| Feature | GitHub Pages | Netlify | Vercel | Cloudflare Pages |
|---------|-------------|---------|--------|-----------------|
| Free tier | Yes | Yes | Yes | Yes |
| Custom domains | Yes | Yes | Yes | Yes |
| HTTPS | Auto | Auto | Auto | Auto |
| Bandwidth | 100GB/mo | 100GB/mo | 100GB/mo | Unlimited |
| Serverless functions | No | Yes | Yes | Yes (Workers) |
| Deploy from Git | Yes | Yes | Yes | Yes |
| Preview deploys | No | Yes | Yes | Yes |
| Build support | Jekyll only | Any | Any | Any |

## Tips for Vibe-Coded Projects

1. **Keep it simple:** Single HTML files are the easiest to host and maintain
2. **Use relative paths:** Never use absolute local paths like `C:\Users\...`
3. **Test locally first:** Open `index.html` in your browser before deploying
4. **Add a `.gitignore`:** Exclude OS files (`.DS_Store`, `Thumbs.db`)
5. **Use `index.html`:** Web servers look for this filename by default
6. **Optimize images:** Large images slow down loading — compress them
7. **Add a favicon:** A small touch that makes your tool look professional
8. **Add meta tags:** Title, description, and Open Graph tags for link previews
