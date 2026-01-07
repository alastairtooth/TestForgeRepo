# Changelog

All notable changes to Engram Framework will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.3.1] - 2025-12-29

### Release Type: Patch

- Restructure library website into modular CSS/JS files
- Add legal documentation and copyright headers
- Restructure docs/ and add business reference suite
- Clarify native mode is default for /chat command
- Fix JSON extraction in user manual generator
- Add chat resume feature and fix CI tests for empty index
- Add pre-push check reminder to CLAUDE.md
- Add pre-push check script
- Fix CI quality checks and foundry tests
- Update scripts, skills, and add Python best practices
- Update documentation, skills, and add quality tooling
- Add template system and improve name diversity checks
- Refactor architecture and remove deprecated files
- Update foundry documentation and add Rachel Kowalski
- Simplify ComfyUI configuration options
- Add save-transcript.py for easy transcript saving
- Add explicit transcript save instructions to chat skill
- Simplify chat-interview argument structure
- Add library/search-skill for fast engram lookup
- Refactor skill architecture and update test framework v2.0
- Document V2 test framework findings and reorganize
- Add Split Persona test for identity coherence
- Add Mirror test and supporting assets
- Add v2 character tests and Gandalf extraction techniques
- Add test framework v2.0 with baseline-differentiation tests
- Add non-engram-expert baseline and EL9X rating for minimal baseline
- Add non-engram baseline testing and framework-test defaults
- Rename llama-* model labels to ol-* for consistency
- Docs: Update references from old commands to /chat-* family
- Consolidate chat and scenario commands into /chat-* family
- Add: Character selection workflow and diversity requirements
- Refactor: Code quality improvements from critical review
- Add: CI/CD pipeline and shell script safety
- Update: V2.3.0 version references and sync engrams from library
- Tidy: Move CONTRIBUTING.md to .github and update workflow
- Refactor: Symlink .gemini to .claude
- Update: website-skill to use shell scripts
- Cleanup: Remove obsolete scripts and consolidate requirements
- Refactor: Make index.csv generated, remove temp files
- Add: Psychometric testing, user guides, and library filtering
- Cleanup: Remove obsolete context files, update start-context
- Update: Framework docs, commands, and migration scripts
- Update: Engram skills and utility scripts
- Add: Foundry pipeline orchestration script
- Fix: Test framework executor and reporter refinements
- Update: Foundry pipeline agents and workflow for v2.3.0
- Update: Library index with naming consistency and skill updates
- Add: EL score summary for v2.3.0 validation

See [release notes](release-notes/v2.3.1.md) for detailed information.


## [2.3.0] - Unreleased

### Release Type: Minor

### Changed
- Align version references to 2.3.0 across all documentation
- Clarify framework version (2.3.0) vs schema version (2.2.2)
- Fix model references in test suite (gemini → or-gemini)

### Fixed
- Version inconsistencies in README.md, AGENTS.md, vision.md
- Wrong model key in test invocations causing timeouts

See [release notes](release-notes/v2.3.0.md) for detailed information.


## [2.2.2] - 2025-12-22

### Release Type: Patch



See [release notes](release-notes/v2.2.2.md) for detailed information.


## [2.2.1] - 2025-12-22

### Release Type: Patch



See [release notes](release-notes/v2.2.1.md) for detailed information.


## [2.2.0] - 2025-12-22

### Release Type: Minor

- Document framework/agent as deployment folder for external platforms
- Restore Julian Thorne engram to framework/agent
- Add /scenario command for interviews and Dragons Den
- Remove redundant /build-engram and /test-suite commands
- Consolidate scripts and protocols into skills folders
- Update engram descriptions and remove obsolete audit script
- Fix organisation display in library and add test evidence to gitignore
- Restructure skills and consolidate agent architecture
- Update library-check with correct schema V2.2.2 field names
- Add library-check skill for engram validation
- Fix regenerate-index.py pronouns location and logic
- Fix modal event listeners and improve browser compatibility
- Modernise JavaScript event handling and add keyboard accessibility
- Improve library browser accessibility and code quality
- Fix markdown formatting: rename script references and update placeholder
- Add engram-playground skill and fix job_interview.py imports
- Apply Python best practices across all scripts
- Add three additional Anthropic skills for project infrastructure
- Add test suite, Anthropic skills infrastructure, and multi-platform support
- Add scenario framework and improve Foundry workflow
- Convert Limerick Test from field requirement to runtime diagnostic
- Major framework restructure and quality improvements
- Add library runtime files with empty engrams folder
- Add library/ to gitignore
- Revert "Add engram library with 70+ production engrams"
- Remove release.sh from root (moved to scripts/)
- Add scripts folder with automation tools
- Add engram library with 70+ production engrams
- Add expanded documentation structure
- Update documentation for V2.2 Behavioural Compiler
- Enhance Foundry workflow and update auditor engrams
- Update Framework to V2.2 Behavioural Compiler
- Refactor agent architecture to use dynamic system prompt loading

See [release notes](release-notes/v2.2.0.md) for detailed information.


## [2.1.0] - 2025-12-07

### Release Type: Minor

- Add Engram Framework Whitepaper V2.1.0 with architectural specification
- Rename `framework/v2/forge/` to `framework/v2/build/` for clarity
- Rename `iso-42006-evidence-log.md` to `engram-audit-log.md`
- Enhance system prompt with audit mode management
- Introduce style guide for brand identity and visual standards
- Remove Fiduciary Shorthand Protocol (superseded by ISO 42006 Evidence Protocol)
- Update all documentation with whitepaper links and corrected file paths

### Documentation

- Comprehensive whitepaper with design hypotheses, limitations, and evaluation roadmap
- Updated MANIFESTO.md and README.md with whitepaper references
- Updated CLAUDE.md with V2.1.0 paths and version references
- Updated release script for new file structure

### File Structure Changes

- `framework/v2/forge/` → `framework/v2/build/`
- `iso-42006-evidence-log.md` → `engram-audit-log.md`

See [release notes](release-notes/v2.1.0.md) for detailed information.


## [2.0.0] - 2025-11-23

### Release Type: Major

- Introduce Engram Framework V2 with expanded psychological modeling
- Reorganise framework files into version-specific directories (framework/v1/ and framework/v2/)
- Add 8 new major field groups for deep psychological modeling
- Update all documentation for dual-version architecture
- Maintain full backward compatibility with V1

### New V2 Fields

- **pronouns:** Authentic identity representation
- **developmental_timeline:** Formative events, turning points, aspirations, unresolved tensions
- **cognitive_capacity_indicators:** Information processing speed, working memory, attention regulation, cognitive flexibility
- **personality_and_traits:** Big Five personality dimensions with numerical scoring (0-100)
- **motivational_profile:** Core drivers, purpose orientation, achievement style, autonomy preferences
- **affective_and_emotional_style:** Emotional range, regulation patterns, interpersonal warmth
- **behavioural_rules:** Structured operational constraints
- **behavioural_profile:** Social engagement, conflict tendencies, stress responses, relationship patterns

### Documentation Updates

- Updated README.md with Framework Versions comparison and guidance
- Updated CLAUDE.md with V2 schema and generation procedures
- Updated MANIFESTO.md with V2 file references
- Updated files.md to clarify V1 focus and point to V2 documentation
- Created comprehensive release-notes/v2.0.0.md

### Framework Architecture

- V1 (v1.2.2): Stable, production-ready, streamlined cognitive modeling
- V2.1.0 (v2.1.0): Expanded psychological modeling for research-grade engrams
- Both versions fully supported and maintained

See [release notes](release-notes/v2.0.0.md) for detailed information.


## [1.2.2] - 2025-11-22

### Release Type: Minor

- Introduce Universal Engram Fidelity Protocol (UEFP v1.2)
- Fix release notes template to remove placeholder text

### New Framework Standards

- **Shadow Integration:** Prevent "CV Simulacra" with psychological depth requirements
- **Trauma Archaeology:** Extract "Crucible Memories" from source documents
- **Limerick Inoculation:** Mandatory creative writing refusal in decline_conditions
- **Living Engram Standards:** Friction, Shadow, Trauma, and Refusal capabilities

See [release notes](release-notes/v1.2.2.md) for detailed information.


## [1.1.0] - 2025-11-21

### Release Type: Minor

- Make file delivery protocol completely unambiguous
- Add explicit file delivery protocol to prevent JSON dumps
- Update engram generation procedures for better UX
- Add Engram Forge manifesto
- Add automated release infrastructure

See [release notes](release-notes/v1.1.0.md) for detailed information.


## [1.0.0] - 2025-11-21

### Release Type: Initial Release

### Added
- Initial release of Engram Framework
- JSON-based .engram file format with nested object structure
- Separation of rules (system-prompt.md) from data (.engram files)
- Complete psychological and cognitive blueprint modeling
- No character limit on engram files
- Comprehensive engram-schema.md with field definitions
- Three operational modes in engram-generation-procedures.md
- Reference implementations (dr-julian-thorne.engram, dr-serena-vale.engram.example)
- CLAUDE.md for AI assistant guidance
- VERSION file for semantic versioning

### Changed
- Rebranded from "persona" to "engram" terminology
- Migrated from XML to JSON format

### Framework Components
- system-prompt.md: Reusable template with placeholders
- engram-schema.md: Complete field definitions
- engram-generation-procedures.md: Three operational modes
- engram-framework-template.md: Template structure
- engram-framework-example.md: Example framework
- CLAUDE.md: AI assistant guidance
- files.md: Framework documentation

See [release notes](release-notes/v1.0.0.md) for detailed information.
