# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.2.2] - 2026-12-22

- Resolve rust/Cargo.toml version lag (1.2.0 -> 1.2.2) and synchronize pyproject.toml, rust/Cargo.toml, and package __version__ for v1.2.2.

## [1.2.0] - 2026-12-12

### Added
- **Encyclopedic Article Target & Editorial Board Medium (`review_team.py`, `cli.py`, `mcp_server.py`):** Added `"encyclopedic_article"` to `TARGET_KINDS` with `_ENCYCLOPEDIC_KEYWORDS` and alias normalization, added `REVIEW_MEDIA["editorial_board"]`, and added the 5-specialist `_DEFAULT_ROSTERS["encyclopedic_article"]` (`Subject-Matter Scholar`, `Primary-Source Fact Verifier`, `Encyclopedic Style & Taxonomy Editor`, `Bibliographic & Citation Auditor`, `Epistemic Neutrality & Logic Arbiter`).
- **Encyclopedic Bridge Delegation (`bridges.py`):** Added `target_surface: str = "general"` to `audit_ste_bridge()`, delegating `"encyclopedic_article"` audits to `eloquence_engine.audit_eloquence` (or `audit_human_presentation`) instead of forcing `audit_ste100(mode="strict")`.

## [1.1.2] - 2026-12-12

### Changed
- Standardized CI matrix, packaging floors, 5-tier smoke tests, and release hygiene.

## [1.1.1] - 2026-12-08

### Added
- Added `docs/spec.md`, `examples/01_quickstart.py`, and `CHANGELOG.md`.
- Added version badge, `## Technical Architecture & Specialist Reference`, and `## Maintainer` sections to `README.md`.

### Changed
- Bumped version to `1.1.1` across `pyproject.toml`, `src/rostra/__init__.py`, `rust/Cargo.toml`, and `README.md`.
- Updated `pyproject.toml` description to highlight pain-first multi-agent debate and Dung AF resolution.
