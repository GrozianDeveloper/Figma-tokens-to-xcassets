#!/bin/bash

# Script to convert Palette.json to Xcode asset catalogs
# Usage: ./convert_colors.sh [option]

set -e

OUTPUT_DIR="Payments/Support/Colors.xcassets"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

print_usage() {
    echo -e "${BLUE}Color Palette to Xcode Assets Converter${NC}"
    echo ""
    echo "Usage: $0 [option]"
    echo ""
    echo "Options:"
    echo "  flat     - Generate flat color structure (recommended for most projects)"
    echo "  nested   - Generate nested color group structure"
    echo "  clean    - Remove existing Colors.xcassets directory"
    echo "  help     - Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0 flat     # Generate flat structure (default)"
    echo "  $0 nested   # Generate nested structure"
    echo "  $0 clean    # Clean up existing assets"
    echo ""
}

check_dependencies() {
    if ! command -v python3 &> /dev/null; then
        echo -e "${RED}Error: Python 3 is required but not installed.${NC}"
        echo "Please install Python 3 and try again."
        exit 1
    fi
}

clean_output() {
    if [ -d "$OUTPUT_DIR" ]; then
        echo -e "${YELLOW}Removing existing Colors.xcassets directory...${NC}"
        rm -rf "$OUTPUT_DIR"
        echo -e "${GREEN}Cleanup complete!${NC}"
    else
        echo -e "${YELLOW}No existing Colors.xcassets directory found.${NC}"
    fi
}

convert_flat() {
    echo -e "${BLUE}Converting palette to flat Xcode assets...${NC}"
    python3 convert_palette_to_xcassets_flat.py "$OUTPUT_DIR"
}

convert_nested() {
    echo -e "${BLUE}Converting palette to nested Xcode assets...${NC}"
    python3 convert_palette_to_xcassets.py "$OUTPUT_DIR"
}

main() {
    # Check if we're in the right directory
    if [ ! -f "convert_colors.sh" ]; then
        echo -e "${RED}Error: Please run this script from the project root directory.${NC}"
        exit 1
    fi

    check_dependencies

    case "${1:-flat}" in
        "flat")
            convert_flat
            ;;
        "nested")
            convert_nested
            ;;
        "clean")
            clean_output
            ;;
        "help"|"-h"|"--help")
            print_usage
            ;;
        *)
            echo -e "${YELLOW}Unknown option: $1${NC}"
            print_usage
            exit 1
            ;;
    esac
}

main "$@"
