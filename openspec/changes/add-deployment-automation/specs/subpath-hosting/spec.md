# Spec Delta

## Purpose

Allows the built static site to be hosted under a subpath (such as a GitHub Pages project site or an Nginx sublocation) while keeping root-path hosting unchanged.

## ADDED Requirements

### Requirement: Site serves under a configured base path
The system SHALL support building the static site with a configurable base path, and when a base path is configured, all internal asset references — HTML documents, bundled JS/CSS, and gallery image URLs resolved from the manifest — SHALL be served from paths under that base path.

#### Scenario: Subpath build references prefixed assets
- **WHEN** the site is built with a base path of `/demo-shelf-SvelteKit-Gallery/`
- **THEN** the built `index.html` and bundle references point under `/demo-shelf-SvelteKit-Gallery/`, and gallery thumbnails and display images load from URLs prefixed with the base path

#### Scenario: Deep link works under a subpath
- **WHEN** a visitor opens the site root URL at the configured subpath on a host with SPA fallback
- **THEN** the gallery page renders with category filters, ordering, and lightbox functioning

### Requirement: Root-path hosting is unchanged
The system SHALL produce identical root-absolute asset URLs as today when no base path is configured, so existing Nginx root deployments are unaffected.

#### Scenario: Default build stays root-absolute
- **WHEN** the site is built without a base path configured
- **THEN** asset URLs remain root-absolute (for example `/gallery/...` and `/_app/...`), matching the current Nginx configuration
