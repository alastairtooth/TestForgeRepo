#!/bin/bash
# Foundry output cleanup script
# Usage: ./scripts/foundry-cleanup.sh [archive|delete]

set -e

# Help text
if [[ "${1:-}" == "--help" || "${1:-}" == "-h" ]]; then
    echo "Usage: $0 [archive|delete]"
    echo ""
    echo "Clean up the foundry/output/ folder."
    echo ""
    echo "Commands:"
    echo "  archive    Zip contents to foundry/archive/ then delete"
    echo "  delete     Delete without archiving"
    echo ""
    echo "Options:"
    echo "  --help, -h    Show this help"
    exit 0
fi

FOUNDRY_OUTPUT="foundry/output"
FOUNDRY_ARCHIVE="foundry/archive"

# Check if output has content
if [ ! -d "$FOUNDRY_OUTPUT" ] || [ -z "$(ls -A $FOUNDRY_OUTPUT 2>/dev/null)" ]; then
    echo "Nothing to clean up - foundry/output/ is empty"
    exit 0
fi

# Count items
ITEM_COUNT=$(find "$FOUNDRY_OUTPUT" -mindepth 1 -maxdepth 1 | wc -l)
echo "Found $ITEM_COUNT item(s) in foundry/output/"

# Function to get next available archive name
get_archive_name() {
    local DATE_PART
    DATE_PART=$(date +%Y-%m-%d)
    local BASE_NAME="archive-foundry-output-${DATE_PART}"
    local ARCHIVE_PATH="${FOUNDRY_ARCHIVE}/${BASE_NAME}.zip"

    # If base name doesn't exist, use it
    if [ ! -f "$ARCHIVE_PATH" ]; then
        echo "${BASE_NAME}.zip"
        return
    fi

    # Find next available version number
    local VERSION=2
    while [ -f "${FOUNDRY_ARCHIVE}/${BASE_NAME}-${VERSION}.zip" ]; do
        ((VERSION++))
    done

    echo "${BASE_NAME}-${VERSION}.zip"
}

case "${1:-}" in
    archive)
        mkdir -p "$FOUNDRY_ARCHIVE"
        ARCHIVE_NAME=$(get_archive_name)
        echo "Archiving to $FOUNDRY_ARCHIVE/$ARCHIVE_NAME..."
        cd "$FOUNDRY_OUTPUT" && zip -rq "../archive/$ARCHIVE_NAME" . && cd - > /dev/null
        echo "Cleaning foundry/output/..."
        rm -rf "${FOUNDRY_OUTPUT:?}"/*
        echo "Done. Archive: $FOUNDRY_ARCHIVE/$ARCHIVE_NAME"
        ;;
    delete)
        echo "Deleting foundry/output/ contents..."
        rm -rf "${FOUNDRY_OUTPUT:?}"/*
        echo "Done."
        ;;
    *)
        echo "Usage: $0 [archive|delete]"
        echo ""
        echo "  archive  - Zip contents to foundry/archive/ then delete"
        echo "  delete   - Delete without archiving"
        exit 1
        ;;
esac
