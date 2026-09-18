# Intelligent Course & Media Platform

A desktop-only static page presenting the LMS idea and its product features, with a learning journey diagram, original SVG course illustrations, and three static UI concepts (student dashboard, PDF tutor, and teacher analytics). No JavaScript or external dependencies.

Edit `LMS_IDEA.md` for features, `scripts/visuals.html` for the UI concepts, and `styles.css` for presentation, then rebuild:

```sh
python3 scripts/render_spec.py
```

Preview locally:

```sh
python3 -m http.server 8765
```

For GitHub Pages, publish the repository root. The page uses `index.html`, `styles.css`, `favicon.svg`, and the `assets/` directory with relative paths.

The earlier technical specification is retained in `LMS_SPEC.md` for reference; it is not displayed on the page.
