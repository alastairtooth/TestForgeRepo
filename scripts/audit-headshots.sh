#!/bin/bash
set -eo pipefail

# Audit headshots in the Engram Library
# Detects misnamed or missing headshot images and offers to fix them

# Help text
if [[ "${1:-}" == "--help" || "${1:-}" == "-h" ]]; then
    echo "Usage: $0"
    echo ""
    echo "Audit headshots in the Engram Library."
    echo "Detects misnamed or missing headshot images and offers to fix them."
    echo ""
    echo "Options:"
    echo "  --help, -h    Show this help"
    exit 0
fi

LIBRARY_DIR="$(dirname "$0")/../library/engrams"

# Colours
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m' # No colour

echo -e "${CYAN}Engram Headshot Audit${NC}"
echo "========================"
echo ""

issues_found=0
fixed=0

# Function to get expected headshot name from folder (slug-based naming)
get_expected_name() {
    local folder="$1"
    # Headshots use slug-based naming: [slug]-headshot.png
    # The slug is the folder name
    basename "$folder"
}

# Scan all engram folders
for classification in fictional real; do
    class_dir="$LIBRARY_DIR/$classification"
    [ -d "$class_dir" ] || continue

    for folder in "$class_dir"/*/; do
        [ -d "$folder" ] || continue

        folder_name=$(basename "$folder")

        # Find engram file
        engram_file=$(find "$folder" -maxdepth 1 -name "*.engram" -type f | head -1)
        if [ -z "$engram_file" ]; then
            echo -e "${YELLOW}⚠ No .engram file in:${NC} $classification/$folder_name"
            continue
        fi

        # Get expected headshot name (slug-based: folder name)
        expected_base=$(get_expected_name "$folder")

        # Check for correctly named headshot
        found_correct=false
        for ext in png jpg jpeg; do
            if [ -f "$folder/${expected_base}-headshot.$ext" ]; then
                found_correct=true
                break
            fi
        done

        if $found_correct; then
            continue
        fi

        # No correct headshot found - check for other images
        mapfile -t images < <(find "$folder" -maxdepth 1 -type f \( -iname "*.png" -o -iname "*.jpg" -o -iname "*.jpeg" \) 2>/dev/null)

        if [ ${#images[@]} -eq 0 ]; then
            echo -e "${YELLOW}⚠ No headshot found:${NC} $classification/$folder_name"
            echo "  Expected: ${expected_base}-headshot.{png,jpg}"
            ((issues_found++))
            continue
        fi

        if [ ${#images[@]} -eq 1 ]; then
            image="${images[0]}"
            image_name=$(basename "$image")
            image_ext="${image_name##*.}"
            new_name="${expected_base}-headshot.${image_ext}"

            echo ""
            echo -e "${RED}✗ Misnamed headshot:${NC} $classification/$folder_name"
            echo -e "  Current:  ${YELLOW}$image_name${NC}"
            echo -e "  Expected: ${GREEN}$new_name${NC}"
            ((issues_found++))

            read -p "  Rename? [y/N] " -n 1 -r
            echo ""
            if [[ $REPLY =~ ^[Yy]$ ]]; then
                mv "$image" "$folder/$new_name"
                echo -e "  ${GREEN}✓ Renamed${NC}"
                ((fixed++))
            fi
        else
            echo ""
            echo -e "${YELLOW}⚠ Multiple images found:${NC} $classification/$folder_name"
            echo "  Expected: ${expected_base}-headshot.{png,jpg}"
            echo "  Found:"
            for img in "${images[@]}"; do
                echo "    - $(basename "$img")"
            done
            ((issues_found++))
        fi
    done
done

echo ""
echo "========================"
if [ $issues_found -eq 0 ]; then
    echo -e "${GREEN}✓ All headshots correctly named${NC}"
else
    echo -e "Issues found: ${YELLOW}$issues_found${NC}"
    echo -e "Fixed: ${GREEN}$fixed${NC}"
fi
