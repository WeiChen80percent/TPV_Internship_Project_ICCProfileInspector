# ICC Profile Inspector

A comprehensive GUI application for inspecting, analyzing, and modifying ICC color profiles. This tool provides both technical analysis and visual representation of color profile data, making it useful for color management professionals, developers, and researchers.

## Features

### Core Functionality
- **Profile Loading**: Support for `.icc` and `.icm` color profiles
- **Header Analysis**: Complete parsing and display of ICC profile header information
- **Tag Inspection**: Detailed view of all profile tags with content preview
- **Visual Analysis**: Interactive charts showing chromaticity coordinates and tone curves
- **Profile Modification**: Edit header fields and tag contents
- **Profile Reconstruction**: Save modified profiles as new ICC files

### Supported Tag Types
- **Text Tags**: `cprt` (copyright), `desc` (description), `dmnd`, `dmdd`
- **XYZ Tags**: `rXYZ`, `gXYZ`, `bXYZ` (color primaries), `wtpt`, `bkpt` (white/black points), `lumi` (luminance)
- **Curve Tags**: `rTRC`, `gTRC`, `bTRC` (tone reproduction curves)
- **Matrix Tags**: `chad` (chromatic adaptation matrix)
- **Measurement Tags**: `meas` (measurement conditions)

### Visualization Features
- **Chromaticity Diagram**: CIE xy chromaticity plot of color primaries and white point
- **Tone Curves**: RGB gamma/tone reproduction curve visualization
- **Interactive Analysis**: Real-time updates when modifying profile data

## Installation

### Prerequisites
```bash
pip install tkinter matplotlib numpy
```

### Running the Application
```bash
python UI_main_reconstruct.py
```

## Usage Guide

### 1. Loading a Profile
1. Click **Browse** to select an ICC profile file (`.icc` or `.icm`)
2. Click **Load** to parse and analyze the profile
3. The application will display a success message when loading is complete

### 2. Header Analysis
Navigate to the **Header** tab to view:
- **Raw Header Data**: Hexadecimal dump of the 128-byte header
- **Parsed Information**: Human-readable header fields including:
  - Profile size, version, and creation date
  - Device class (input, display, output, etc.)
  - Color spaces (RGB, CMYK, Lab, etc.)
  - Manufacturer and device model information
  - Rendering intent and illuminant data

### 3. Tag Inspection
The **Tags** tab provides:
- **Tag Table**: List of all tags with signatures, offsets, sizes, and content previews
- **Tag Details**: Detailed view of selected tag contents
- **Raw Data Display**: Hexadecimal view of tag data

### 4. Visual Analysis
The **Visualization** tab shows:
- **Chromaticity Diagram**: xy coordinates of RGB primaries, white point and black point
- **RGB Tone Curves**: Individual tone reproduction curves for red, green, and blue channels

### 5. Modifying Profiles

#### Header Modification
1. Click **Modify Header** to open the modification dialog
2. **Basic Info Tab**: Edit core profile information
   - CMM Type, Profile Version, Primary Platform
   - Device Manufacturer, Model, Creator
   - Rendering Intent
3. **Flags & Attributes Tab**: Configure profile flags and device attributes
   - Embedded/Independent flags
   - Reflective/Transparent, Glossy/Matte, Negative/Positive,Black & White/Color attributes
4. Click **Apply Changes** to update the profile

#### Tag Modification
1. Select a tag in the Tags table
2. Click **Modify Selected Tag** to open the appropriate editor:
   - **Text Tags**: Simple text input for copyright and description tags
   - **XYZ Tags**: Numeric input for X, Y, Z tristimulus values
   - **Matrix Tags**: 3×3 matrix editor for chromatic adaptation
   - **Curve Tags**: Choose between linear, gamma, or lookup table curves
   - **Measurement Tags**: Complete measurement condition parameters

### 6. Saving Modified Profiles
1. After making modifications, use **File > Save Reconstructed**
2. Choose a filename and location for the new ICC profile
3. The application will rebuild the profile structure and save the file

## Technical Details

### Profile Structure
The application handles the standard ICC profile format:
- **128-byte Header**: Profile metadata and key parameters
- **Tag Table**: Directory of all tags with offsets and sizes
- **Tag Data**: Individual tag contents with type-specific encoding

### Supported Profile Types
- Input profiles (scanners, cameras)
- Display profiles (monitors)
- Output profiles (printers)
- Device link profiles
- Color space conversion profiles

### Data Validation
- Automatic profile size recalculation
- MD5 profile ID generation
- Timestamp updates on modification
- Data alignment and padding

## File Structure

```
ICC Profile Inspector/
├── UI_main_reconstruct.py    # Main application file
├── README.md                 # This documentation
└── examples/                 # Sample ICC profiles (if available)
```

## Key Components

### ICCProfileInspector Class
Main application class handling:
- UI initialization and management
- Profile parsing and data storage
- Visualization rendering
- File operations

### Data Storage Structure
```python
profile_data = {
    'header_raw': bytearray,           # Raw 128-byte header
    'header_parsed': dict,             # Parsed header fields
    'tag_count_var': int,              # Number of tags
    'tag_entries_raw': list,           # Tag directory entries
    'tags_table_raw': bytearray,       # Raw tag table
    'tags_raw': bytearray,             # Raw tag data
    'tags_parsed': dict,               # Parsed tag contents
}
```

## Troubleshooting

### Common Issues
1. **Profile Loading Errors**: Ensure the file is a valid ICC profile
2. **Modification Failures**: Check that all required fields are properly formatted
3. **Visualization Issues**: Verify that profile contains the necessary color tags

### Error Messages
- "Please select a profile file first": Choose a file before clicking Load
- "Failed to load profile": File may be corrupted or not a valid ICC profile
- "Tag modification not supported": Some complex tag types are read-only

## Contributing

To extend the application:
1. Create corresponding modification dialogs for new tag types
2. Update the visualization code for additional chart types
3. Ensure proper data validation and error handling
4. Better graphical user interface


## Credits

Developed for color management research and ICC profile analysis. Uses Python tkinter for GUI, matplotlib for visualization, and follows ICC specification standards.