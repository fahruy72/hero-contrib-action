<h1 align="center">hero-contrib-action</h1>

<p align="center">
  GitHub Action that turns your contribution graph into an animated 16-bit superhero leaping from commit to commit.
</p>

<p align="center">
  <a href="https://github.com/fahruy72/hero-contrib-action/stargazers">
    <img src="https://img.shields.io/github/stars/fahruy72/hero-contrib-action?style=for-the-badge&color=f43f5e&labelColor=090d16" alt="GitHub Stars" />
  </a>
  <a href="./LICENSE">
    <img src="https://img.shields.io/badge/License-MIT-38bdf8?style=for-the-badge&labelColor=090d16" alt="MIT License" />
  </a>
  <img src="https://img.shields.io/badge/Zero%20Deps-Python%20Stdlib-2dd4bf?style=for-the-badge&labelColor=090d16" alt="Zero Dependencies" />
</p>

<p align="center">
  <img src="./examples/spiderman.svg" alt="Spider-Man Contribution Sweep Preview" width="100%" />
</p>

## 30-Second Setup

1. Create `.github/workflows/hero.yml` in your `<username>/<username>` profile repository:

```yaml
name: Generate Hero Contribution Grid

on:
  schedule:
    - cron: "0 */12 * * *"
  workflow_dispatch:
  push:
    branches:
      - main

jobs:
  generate:
    permissions:
      contents: write
    runs-on: ubuntu-latest
    steps:
      - name: Generate 16-bit Hero SVG
        uses: fahruy72/hero-contrib-action@v1
        with:
          github_user_name: ${{ github.repository_owner }}
          hero: spiderman

      - name: Push SVG to output branch
        uses: crazy-max/ghaction-github-pages@v4
        with:
          target_branch: output
          build_dir: dist
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```

2. Add this to your profile `README.md`:

```html
<p align="center">
  <img src="https://raw.githubusercontent.com/YOUR_USERNAME/YOUR_USERNAME/output/hero-contribution.svg" width="100%" />
</p>
```

3. Run the workflow once from your repository **Actions** tab (or push to `main`).

## Available Heroes

| `hero` value | Character | Beam / Effect |
| :--- | :--- | :--- |
| `spiderman` | Spider-Man | Web strand + Spider-Sense |
| `ironman` | Iron Man | Golden repulsor beam |
| `batman` | Batman | Steel grapnel line |
| `cyberpunk` | Neon Cyber Runner | Teal cyber-tether |

## Inputs

| Input | Default | Options / Notes |
| :--- | :--- | :--- |
| `github_user_name` | `${{ github.repository_owner }}` | GitHub username to render. |
| `github_token` | `${{ github.token }}` | Token used to query the GraphQL contribution calendar. |
| `hero` | `spiderman` | `spiderman`, `ironman`, `batman`, `cyberpunk`. |
| `theme` | `transparent` | `transparent` (blends with GitHub) or `dark` (`#090d16` card). |
| `speed` | `fast` | `fast` (`8s` loop) or `normal` (`14s` loop). |
| `output` | `dist/hero-contribution.svg` | Output path for the generated SVG. |

## License

MIT — see [LICENSE](./LICENSE). Built by [fahruy72](https://github.com/fahruy72).
