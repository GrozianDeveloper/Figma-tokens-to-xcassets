
# Color Palette to Xcode Assets Converter

Script converts json output of [Design Tokens Manager](https://www.figma.com/community/plugin/1263743870981744253/design-tokens-manager)

This tool converts your `Palette.json` color definitions into Xcode asset catalogs (`.xcassets`) that can be directly used in your SwiftUI project.

## What It Does

The converter takes your color palette JSON file and generates the proper directory structure and `Contents.json` files that Xcode expects for color assets. This allows you to use your custom colors directly in SwiftUI with `Color('colorName')`.

You can customize remove prefixes and suffixes of colors
for example `pl_Green500.colorset`, would look like in flat structure `Green500` or `500` in nested

## Files Included

- **`convert_colors.sh`** - Easy-to-use shell script wrapper. Set OUTPUT_DIR variable, to use
- **`convert_palette_to_xcassets.py`** - Creates nested color group structure
- **`convert_palette_to_xcassets_flat.py`** - Creates flat color structure (recommended)

## Quick Start

### Option 1: Using the Shell Script (Recommended)

```bash
# Generate flat color structure (most common use case)
./convert_colors.sh flat

# Generate nested color group structure
./convert_colors.sh nested

# Clean up existing assets
./convert_colors.sh clean

# Show help
./convert_colors.sh help
```

### Option 2: Using Python Scripts Directly

```bash
# Flat structure
python3 convert_palette_to_xcassets_flat.py Payments/Support/Palette.json Payments/Support/Colors.xcassets

# Nested structure
python3 convert_palette_to_xcassets.py Payments/Support/Palette.json Payments/Support/Colors.xcassets
```

## Output Structure

### Flat Structure (Recommended)
```
Colors.xcassets/
├── Contents.json
├── Green500.colorset/
│   └── Contents.json
├── Green600.colorset/
│   └── Contents.json
├── Blue500.colorset/
│   └── Contents.json
└── ...
```

### Nested Structure
```
Colors.xcassets/
├── Contents.json
├── Green.colorset/
│   ├── Contents.json
│   ├── 500.colorset/
│   │   └── Contents.json
│   └── 600.colorset/
│       └── Contents.json
└── ...
```

## Usage in Xcode

1. **Add to Project**: Drag the generated `Colors.xcassets` folder into your Xcode project
2. **Target Selection**: Make sure "Add to target" is checked for your app target
3. **Use in Code**: Reference colors in your SwiftUI views:

```swift
import SwiftUI

struct ContentView: View {
    var body: some View {
        Rectangle()
            .fill(.green500)
    }
}
```


## Requirements

- Python 3.6 or higher
- macOS (for Xcode compatibility)
- Your `Palette.json` file in the expected location

## Troubleshooting

### "Palette file not found" Error
Make sure you're running the script from the project root directory where `convert_colors.sh` is located.

### "Python 3 is required" Error
Install Python 3 from [python.org](https://python.org) or using Homebrew:
```bash
brew install python3
```

### Colors not showing in Xcode
1. Ensure the `.xcassets` folder is added to your project target
2. Clean and rebuild your project
3. Check that the color names in code match exactly (case-sensitive)

## Customization

You can modify the scripts to:
- Change the color space (currently set to "srgb")
- Add support for dark mode variants
- Include additional color properties
- Modify the output directory structure

## Example Output

After running the converter, you'll see output like:
```
Converting palette to flat Xcode assets in: Payments/Support/Colors.xcassets
Processing color group: Red
  - Red950: #1c0700
  - Red900: #350c00
  - Red850: #4d1100
  ...
Processing color group: Blue
  - 950: #020a0f
  - 900: #071826
  ...

Conversion complete! Generated 156 individual colors.
Output directory: Payments/Support/Colors.xcassets
```

## Support

If you encounter issues:
1. Check that all dependencies are installed
2. Verify your `Palette.json` file is valid JSON
3. Ensure you have write permissions in the output directory
4. Try the cleanup option and regenerate

The flat structure is recommended for most projects as it provides direct access to all colors without nested navigation.
