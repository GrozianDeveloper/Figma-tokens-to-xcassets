#!/usr/bin/env python3
"""
Script to convert multiple color JSON files to Xcode asset catalogs (xcassets)
This version creates a flat structure where each color is directly accessible,
which is more common in Xcode projects.
"""

import json
import os
import sys
from pathlib import Path

# Configuration arrays for easy updates
PREFIXES_TO_REMOVE = [
    "ds_TextButton",
    "ds_Text", 
    "ds_Bg", 
    "ds_Stroke", 
    "ds_Icon", 
    "ds_Divider"
]

SUFFIXES_TO_REMOVE = [
    "_Const"
]

def hex_to_rgb_components(hex_value):
    """Convert hex color to RGB components in 0x00-0xFF format"""
    if not hex_value or not isinstance(hex_value, str):
        return None
    
    # Remove # if present
    hex_clean = hex_value.lstrip('#')
    
    # Handle different hex formats
    if len(hex_clean) == 6:
        # Standard 6-digit hex (RRGGBB)
        red = int(hex_clean[0:2], 16)
        green = int(hex_clean[2:4], 16)
        blue = int(hex_clean[4:6], 16)
        alpha = 1.0
    elif len(hex_clean) == 8:
        # 8-digit hex (RRGGBBAA)
        red = int(hex_clean[0:2], 16)
        green = int(hex_clean[2:4], 16)
        blue = int(hex_clean[4:6], 16)
        alpha = int(hex_clean[6:8], 16) / 255.0
    else:
        return None
    
    return {
        "red": f"0x{red:02X}",
        "blue": f"0x{blue:02X}",
        "green": f"0x{green:02X}",
        "alpha": f"{alpha:.3f}"
    }

def create_color_set_contents(hex_value, is_design_system=False, theme_name=None):
    """Create the Contents.json content for a color set with proper Xcode format"""
    
    # Convert hex to RGB components
    rgb_components = hex_to_rgb_components(hex_value)
    if not rgb_components:
        # Fallback to hex if conversion fails
        return {
            "colors": [
                {
                    "color": {
                        "color-space": "srgb",
                        "value": hex_value
                    },
                    "idiom": "universal"
                }
            ],
            "info": {
                "author": "xcode",
                "version": 1
            }
        }
    
    if is_design_system and theme_name:
        # Create appearance-based color for design system
        if theme_name.lower() == "dark":
            # Dark theme color
            return {
                "colors": [
                    {
                        "appearances": [
                            {
                                "appearance": "luminosity",
                                "value": "dark"
                            }
                        ],
                        "color": {
                            "color-space": "srgb",
                            "components": {
                                "alpha": rgb_components["alpha"],
                                "blue": rgb_components["blue"],
                                "green": rgb_components["green"],
                                "red": rgb_components["red"]
                            }
                        },
                        "idiom": "universal"
                    }
                ],
                "info": {
                    "author": "xcode",
                    "version": 1
                }
            }
        else:
            # Light theme color (default)
            return {
                "colors": [
                    {
                        "color": {
                            "color-space": "srgb",
                            "components": {
                                "alpha": rgb_components["alpha"],
                                "blue": rgb_components["blue"],
                                "green": rgb_components["green"],
                                "red": rgb_components["red"]
                            }
                        },
                        "idiom": "universal"
                    }
                ],
                "info": {
                    "author": "xcode",
                    "version": 1
                }
            }
    else:
        # Universal color (palette colors)
        return {
            "colors": [
                {
                    "color": {
                        "color-space": "srgb",
                        "components": {
                            "alpha": rgb_components["alpha"],
                            "blue": rgb_components["blue"],
                            "green": rgb_components["green"],
                            "red": rgb_components["red"]
                        }
                    },
                    "idiom": "universal"
                }
            ],
            "info": {
                "author": "xcode",
                "version": 1
            }
        }

def remove_prefixes_and_suffixes(color_name):
    """Remove configured prefixes and suffixes from color name (case insensitive)"""
    clean_name = color_name
    
    # Remove prefixes (case insensitive)
    for prefix in PREFIXES_TO_REMOVE:
        if clean_name.lower().startswith(prefix.lower()):
            clean_name = clean_name[len(prefix):]
            break
    
    # Remove suffixes (case insensitive)
    for suffix in SUFFIXES_TO_REMOVE:
        if clean_name.lower().endswith(suffix.lower()):
            clean_name = clean_name[:-len(suffix)]
            break
    
    return clean_name

def get_color_name_without_prefix(color_name, group_name):
    """Remove the prefix from color name to get clean name"""
    # Handle group names with underscores by replacing them with empty string
    clean_group_name = group_name.replace("_", "")
    prefix = f"pl_{clean_group_name}"
    
    if color_name.startswith(prefix):
        clean_name = color_name[len(prefix):]
        # Handle edge case where removing prefix results in empty string
        if clean_name == "":
            return "base"  # Use "base" for colors like pl_Black, pl_White
        return clean_name
    
    # Fallback: if the exact prefix doesn't match, try to find the group name
    # This handles cases where the group name might have different formatting
    for word in group_name.split("_"):
        if word.lower() in color_name.lower():
            # Find the position after the group name and remove it
            start_pos = color_name.lower().find(word.lower()) + len(word)
            if start_pos < len(color_name):
                clean_name = color_name[start_pos:]
                # Handle edge case where removing prefix results in empty string
                if clean_name == "":
                    return "base"
                return clean_name
    
    return color_name

def extract_hex_value(color_obj, palette_data=None):
    """Extract hex value from color object, handling different formats and resolving references"""
    if isinstance(color_obj, dict):
        if "$value" in color_obj:
            value = color_obj["$value"]
            # Handle references like "{White.pl_White}" or "{Cool_Grey.pl_CoolGrey5}"
            if isinstance(value, str) and value.startswith("{") and value.endswith("}"):
                # Extract the color name from reference
                color_ref = value[1:-1]  # Remove { and }
                # Try to resolve the reference to actual hex value
                if palette_data:
                    resolved_value = resolve_color_reference(color_ref, palette_data)
                    if resolved_value:
                        return resolved_value
                return color_ref  # Return reference if can't resolve
            # Handle direct hex values like "#f4430e"
            elif isinstance(value, str) and value.startswith("#"):
                return value
            return value
        elif "value" in color_obj:
            return color_obj["value"]
    elif isinstance(color_obj, str):
        return color_obj
    return None

def resolve_color_reference(color_ref, palette_data):
    """Resolve a color reference like 'GroupName.colorName' to its hex value"""
    # Parse the reference format: "GroupName.colorName"
    if "." in color_ref:
        group_name, color_name = color_ref.split(".", 1)
        if group_name in palette_data and color_name in palette_data[group_name]:
            color_obj = palette_data[group_name][color_name]
            # Extract the hex value from the referenced color
            if isinstance(color_obj, dict) and "$value" in color_obj:
                return color_obj["$value"]
    return None

def convert_colors_to_xcassets_flat(output_dir):
    """Convert all color JSON files to Xcode asset catalogs with flat structure"""
    
    # Get the script directory to find JSON files
    script_dir = Path(__file__).parent
    
    # Define file paths
    palette_file = script_dir / "Palette.json"
    color_dark_file = script_dir / "Color Dark.json"
    color_light_file = script_dir / "Color Light.json"
    
    # Check which files exist
    files_to_process = []
    if palette_file.exists():
        files_to_process.append(("Palette.json", palette_file))
    if color_dark_file.exists():
        files_to_process.append(("Color Dark.json", color_dark_file))
    if color_light_file.exists():
        files_to_process.append(("Color Light.json", color_light_file))
    
    if not files_to_process:
        print("Error: No color JSON files found in the script directory")
        return False
    
    # Create output directory if it doesn't exist
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    # Create the main Contents.json for the asset catalog
    catalog_contents = {
        "info": {
            "author": "xcode",
            "version": 1
        }
    }
    
    with open(output_path / "Contents.json", 'w') as f:
        json.dump(catalog_contents, f, indent=2)
    
    print(f"Converting color files to flat Xcode assets in: {output_path}")
    print(f"Found {len(files_to_process)} file(s) to process")
    
    total_colors = 0
    palette_data = None
    
    # Process each file
    for file_name, file_path in files_to_process:
        print(f"\nProcessing {file_name}...")
        
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)
        except FileNotFoundError:
            print(f"  Error: File not found at {file_path}")
            continue
        except json.JSONDecodeError as e:
            print(f"  Error: Invalid JSON in {file_name}: {e}")
            continue
        
        if file_name == "Palette.json":
            palette_data = data  # Store palette data for reference resolution
            colors_added = process_palette_colors_flat(data, output_path)
            total_colors += colors_added
        elif file_name == "Color Dark.json":
            colors_added = process_design_system_colors_flat(data, output_path, "Dark", palette_data)
            total_colors += colors_added
        elif file_name == "Color Light.json":
            colors_added = process_design_system_colors_flat(data, output_path, "Light", palette_data)
            total_colors += colors_added
    
    print(f"\nConversion complete! Generated {total_colors} total colors.")
    print(f"Output directory: {output_path}")
    return True

def process_palette_colors_flat(palette_data, output_path):
    """Process Palette.json colors (base color palette) in flat structure"""
    print("Processing Palette.json (base colors)...")
    
    total_colors = 0
    
    for group_name, colors in palette_data.items():
        print(f"  Processing color group: {group_name}")
        
        # Process each color in the group
        for color_name, color_obj in colors.items():
            hex_value = extract_hex_value(color_obj)
            if hex_value:
                # Get clean color name without prefix
                clean_color_name = get_color_name_without_prefix(color_name, group_name)
                print(f"    - {color_name} -> {clean_color_name}: {hex_value}")
                
                # Create individual color directory (flat structure)
                color_dir = output_path / f"{clean_color_name}.colorset"
                color_dir.mkdir(exist_ok=True)
                
                # Create Contents.json for the individual color (flat structure)
                color_contents = create_color_set_contents(hex_value, is_design_system=False)
                with open(color_dir / "Contents.json", 'w') as f:
                    json.dump(color_contents, f, indent=2)
                
                total_colors += 1
    
    return total_colors

def process_design_system_colors_flat(design_system_data, output_path, theme_name, palette_data=None):
    """Process design system colors (Color Dark.json or Color Light.json) in flat structure"""
    print(f"Processing {theme_name} (design system colors)...")
    
    total_colors = 0
    
    for category_name, categories in design_system_data.items():
        print(f"  Processing category: {category_name}")
        
        # Process subcategories
        for subcategory_name, subcategories in categories.items():
            print(f"    Processing subcategory: {subcategory_name}")
            
            # Process individual colors
            for color_name, color_obj in subcategories.items():
                hex_value = extract_hex_value(color_obj, palette_data)
                if hex_value:
                    # Clean the color name by removing prefixes and suffixes
                    clean_color_name = remove_prefixes_and_suffixes(color_name)
                    # Add theme prefix to avoid conflicts
                    final_color_name = f"{theme_name}_{clean_color_name}"
                    print(f"      - {color_name} -> {final_color_name}: {hex_value}")
                    
                    # Create individual color directory
                    color_dir = output_path / f"{final_color_name}.colorset"
                    color_dir.mkdir(exist_ok=True)
                    
                    # Create Contents.json for the individual color
                    color_contents = create_color_set_contents(hex_value, is_design_system=True, theme_name=theme_name)
                    with open(color_dir / "Contents.json", 'w') as f:
                        json.dump(color_contents, f, indent=2)
                    
                    total_colors += 1
    
    return total_colors

def main():
    """Main function"""
    if len(sys.argv) != 2:
        print("Usage: python3 convert_palette_to_xcassets_flat.py <output_directory>")
        print("Example: python3 convert_palette_to_xcassets_flat.py Support/Colors.xcassets")
        sys.exit(1)
    
    output_dir = sys.argv[1]
    
    success = convert_colors_to_xcassets_flat(output_dir)
    if success:
        print("\n✅ Successfully converted all color files to flat Xcode assets!")
        print("\nTo use in your Xcode project:")
        print("1. Drag the generated .xcassets folder into your Xcode project")
        print("2. Make sure 'Add to target' is checked for your app target")
        print("3. Use the colors in your SwiftUI code like:")
        print("   - Palette colors: Color('500') or Color('4Alpha')")
        print("   - Design system colors: Color('Dark_TextPrimary') or Color('Light_BgSysFull')")
        print("\nNote: This creates a flat structure where each color is directly accessible.")
    else:
        print("\n❌ Conversion failed!")
        sys.exit(1)

if __name__ == "__main__":
    main()
