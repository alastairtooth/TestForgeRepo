#!/bin/bash

# Engram Framework Release Script
# Usage: ./release.sh [major|minor|patch]

set -euo pipefail

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Help text
if [[ "${1:-}" == "--help" || "${1:-}" == "-h" ]]; then
    echo "Usage: $0 [major|minor|patch]"
    echo ""
    echo "Create a new release of the Engram Framework."
    echo ""
    echo "Release types:"
    echo "  major    Increment major version (breaking changes)"
    echo "  minor    Increment minor version (new features)"
    echo "  patch    Increment patch version (bug fixes)"
    echo ""
    echo "Options:"
    echo "  --help, -h    Show this help"
    echo ""
    echo "This script will:"
    echo "  - Update VERSION file"
    echo "  - Generate release notes"
    echo "  - Update CHANGELOG.md"
    echo "  - Create git commit and tag"
    echo "  - Push to remote"
    exit 0
fi

# Validate argument
if [ $# -ne 1 ]; then
    echo -e "${RED}Error: Release type required${NC}"
    echo "Usage: ./release.sh [major|minor|patch]"
    exit 1
fi

RELEASE_TYPE=$1

if [[ ! "$RELEASE_TYPE" =~ ^(major|minor|patch)$ ]]; then
    echo -e "${RED}Error: Invalid release type. Must be major, minor, or patch${NC}"
    exit 1
fi

# Check if we're in a git repository
if ! git rev-parse --git-dir > /dev/null 2>&1; then
    echo -e "${RED}Error: Not in a git repository${NC}"
    exit 1
fi

# Check for uncommitted changes
if ! git diff-index --quiet HEAD --; then
    echo -e "${RED}Error: You have uncommitted changes. Please commit or stash them first.${NC}"
    exit 1
fi

# Read current version
if [ ! -f VERSION ]; then
    echo -e "${RED}Error: VERSION file not found${NC}"
    exit 1
fi

CURRENT_VERSION=$(cat VERSION)
echo -e "${YELLOW}Current version: ${CURRENT_VERSION}${NC}"

# Parse version
IFS='.' read -r MAJOR MINOR PATCH <<< "$CURRENT_VERSION"

# Increment version based on type
case $RELEASE_TYPE in
    major)
        MAJOR=$((MAJOR + 1))
        MINOR=0
        PATCH=0
        ;;
    minor)
        MINOR=$((MINOR + 1))
        PATCH=0
        ;;
    patch)
        PATCH=$((PATCH + 1))
        ;;
esac

NEW_VERSION="${MAJOR}.${MINOR}.${PATCH}"
echo -e "${GREEN}New version: ${NEW_VERSION}${NC}"

# Get git log since last tag
LAST_TAG=$(git describe --tags --abbrev=0 2>/dev/null || echo "")
if [ -z "$LAST_TAG" ]; then
    echo -e "${YELLOW}No previous tag found. Using all commits.${NC}"
    COMMITS=$(git log --pretty=format:"- %s" --no-merges)
else
    echo -e "${YELLOW}Getting commits since ${LAST_TAG}${NC}"
    COMMITS=$(git log "${LAST_TAG}"..HEAD --pretty=format:"- %s" --no-merges)
fi

# Create release-notes directory if it doesn't exist
mkdir -p release-notes

# Generate release notes
RELEASE_DATE=$(date +%Y-%m-%d)
RELEASE_NOTES_FILE="release-notes/v${NEW_VERSION}.md"

cat > "$RELEASE_NOTES_FILE" << EOF
# Release Notes: v${NEW_VERSION}

**Release Date:** ${RELEASE_DATE}
**Release Type:** ${RELEASE_TYPE^} Release

## Summary

This ${RELEASE_TYPE} release includes improvements and updates to the Engram Framework.

## Changes

${COMMITS}

## Breaking Changes

EOF

if [ "$RELEASE_TYPE" = "major" ]; then
    {
        echo "⚠️ This is a major version release and may contain breaking changes."
        echo ""
        echo "Please review the changes above carefully."
    } >> "$RELEASE_NOTES_FILE"
else
    echo "None - This release is backward compatible." >> "$RELEASE_NOTES_FILE"
fi

cat >> "$RELEASE_NOTES_FILE" << EOF

## Migration Guide

No migration required for this release.

## Contributors

- Darren Benson (Engram Labs UK)
- Claude (AI Assistant - Anthropic)

---

**Repository:** https://github.com/Engram-Labs-UK/engram-forge
**Framework Version:** ${NEW_VERSION}
EOF

echo -e "${GREEN}Release notes created: ${RELEASE_NOTES_FILE}${NC}"

# Update or create CHANGELOG.md
if [ ! -f CHANGELOG.md ]; then
    cat > CHANGELOG.md << EOF
# Changelog

All notable changes to Engram Framework will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

EOF
fi

# Prepend new version to CHANGELOG.md
TEMP_FILE=$(mktemp)
{
    head -n 6 CHANGELOG.md
    echo ""
    echo "## [${NEW_VERSION}] - ${RELEASE_DATE}"
    echo ""
    echo "### Release Type: ${RELEASE_TYPE^}"
    echo ""
    echo "${COMMITS}"
    echo ""
    echo "See [release notes](release-notes/v${NEW_VERSION}.md) for detailed information."
    echo ""
    tail -n +7 CHANGELOG.md
} > "$TEMP_FILE"
mv "$TEMP_FILE" CHANGELOG.md

echo -e "${GREEN}CHANGELOG.md updated${NC}"

# Update VERSION file
echo "$NEW_VERSION" > VERSION
echo -e "${GREEN}VERSION file updated to ${NEW_VERSION}${NC}"

# Update documentation headers (only for major and minor releases)
if [ "$RELEASE_TYPE" = "major" ] || [ "$RELEASE_TYPE" = "minor" ]; then
    echo -e "${YELLOW}Updating documentation headers...${NC}"

    # Update framework/system/ files
    if [ -f framework/system/system-prompt.md ]; then
        sed -i "s/Engram Framework v[0-9]\+\.[0-9]\+\.[0-9]\+/Engram Framework v${NEW_VERSION}/g" framework/system/system-prompt.md
        sed -i "s/Engram Framework V[0-9]\+\.[0-9]\+\.[0-9]\+/Engram Framework V${NEW_VERSION}/g" framework/system/system-prompt.md
    fi

    # Update framework/agent/ files
    if [ -f framework/agent/engram-schema.md ]; then
        sed -i "s/Engram Framework v[0-9]\+\.[0-9]\+\.[0-9]\+/Engram Framework v${NEW_VERSION}/g" framework/agent/engram-schema.md
        sed -i "s/Engram Framework V[0-9]\+\.[0-9]\+\.[0-9]\+/Engram Framework V${NEW_VERSION}/g" framework/agent/engram-schema.md
    fi
    if [ -f framework/agent/files.md ]; then
        sed -i "s/Engram Framework v[0-9]\+\.[0-9]\+\.[0-9]\+/Engram Framework v${NEW_VERSION}/g" framework/agent/files.md
        sed -i "s/Engram Framework V[0-9]\+\.[0-9]\+\.[0-9]\+/Engram Framework V${NEW_VERSION}/g" framework/agent/files.md
    fi

    # Update root documentation files
    if [ -f CLAUDE.md ]; then
        sed -i "s/Engram Framework v[0-9]\+\.[0-9]\+\.[0-9]\+/Engram Framework v${NEW_VERSION}/g" CLAUDE.md
    fi
    if [ -f docs/Engram-Framework-Vision.md ]; then
        sed -i "s/Engram Framework v[0-9]\+\.[0-9]\+\.[0-9]\+/Engram Framework v${NEW_VERSION}/g" docs/Engram-Framework-Vision.md
    fi
    if [ -f README.md ]; then
        sed -i "s/Engram Framework v[0-9]\+\.[0-9]\+\.[0-9]\+/Engram Framework v${NEW_VERSION}/g" README.md
    fi

    echo -e "${GREEN}Documentation headers updated${NC}"
fi

# Git operations
echo -e "${YELLOW}Staging changes...${NC}"
git add VERSION CHANGELOG.md "$RELEASE_NOTES_FILE"

if [ "$RELEASE_TYPE" = "major" ] || [ "$RELEASE_TYPE" = "minor" ]; then
    git add framework/system/*.md framework/agent/*.md CLAUDE.md docs/Engram-Framework-Vision.md README.md 2>/dev/null || true
fi

echo -e "${YELLOW}Creating commit...${NC}"
git commit -m "Release Engram Framework v${NEW_VERSION}

Release type: ${RELEASE_TYPE^}
Previous version: ${CURRENT_VERSION}

See release-notes/v${NEW_VERSION}.md for details.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

Co-Authored-By: Claude <noreply@anthropic.com>"

echo -e "${YELLOW}Creating git tag...${NC}"
TAG_MESSAGE="Release v${NEW_VERSION}: ${RELEASE_TYPE^} Release

Release Date: ${RELEASE_DATE}

$(cat "$RELEASE_NOTES_FILE")

---
Generated by Engram Framework release script"

git tag -a "v${NEW_VERSION}" -m "$TAG_MESSAGE"

echo -e "${YELLOW}Pushing to remote...${NC}"
git push origin main
git push origin "v${NEW_VERSION}"

echo ""
echo -e "${GREEN}✅ Release v${NEW_VERSION} completed successfully!${NC}"
echo ""
echo "Summary:"
echo "  - Version bumped: ${CURRENT_VERSION} → ${NEW_VERSION}"
echo "  - Release notes: ${RELEASE_NOTES_FILE}"
echo "  - CHANGELOG.md updated"
echo "  - Git tag created: v${NEW_VERSION}"
echo "  - Changes pushed to remote"
echo ""
echo "Next steps:"
echo "  - Review release notes at ${RELEASE_NOTES_FILE}"
echo "  - Check GitHub releases page"
echo "  - Announce the release"
