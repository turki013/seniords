# Changelog

All notable changes to SeniorDS are documented here.
Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Versioning: [SemVer](https://semver.org/).

<!--
HOW TO ADD YOUR CHANGE (in the same PR as your code)

1. Edit only the [Unreleased] section. Released versions are history.
2. Add ONE line at the END of the matching category:
   - Short description of the change (#PR) @your-username
3. Categories: Added, Changed, Deprecated, Removed, Fixed, Security.
   Don't create new ones, and don't delete empty ones under [Unreleased].
4. Merge conflict here? Keep BOTH lines.
-->

## [Unreleased]

### Added
- `/take` command to self-assign issues, and a workflow that unassigns inactive ones @turki013

### Changed

### Deprecated

### Removed

### Fixed
- Guard undefined WAPE and infinite bootstrap values, with edge-case tests (#11) @Sumit-tech01
- Compare group-blind and group-aware training on matched test rows and equal training sizes (issue #7) @Sumit-tech01

### Security

## [1.1.0] - 2026-12-13

### Added
- Audit of feature availability against prediction cutoffs (#6) @Tejaa11

### Changed
- Rebrand to SeniorDS (#4) @turki013

### Fixed
- Leakage masks are now nullable, and availability is checked at the cutoff (#6) @Tejaa11

## [1.0.1] - 2026-11-12

### Fixed
- Closed false-positive and critical-input gaps, and made the CI test matrix real (#3) @turki013

## [1.0.0] - 2026-11-12

### Added
- Initial release: the skill, `dstk` helpers, report templates, tests and CI
- Five example datasets with guards that fire on them (#2) @turki013

### Fixed
- Test suite runs anywhere and no longer crashes on Arabic output (#1) @turki013

[Unreleased]: https://github.com/turki013/seniords/compare/v1.1.0...HEAD
[1.1.0]: https://github.com/turki013/seniords/compare/v1.0.1...v1.1.0
[1.0.1]: https://github.com/turki013/seniords/compare/v1.0.0...v1.0.1
[1.0.0]: https://github.com/turki013/seniords/releases/tag/v1.0.0
