# SharePoint/OneDrive Orphan Finder - Python GUI

[![Buy Me a Coffee](https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png)](https://buymeacoffee.com/goofoo)

**A Python GUI application to find orphaned SharePoint/OneDrive sync folders no longer linked to active accounts.**

Converts the PowerShell script to a user-friendly GUI with better visualization and export capabilities.

## 🎯 What It Does

Scans your computer for folders that appear to be former SharePoint or OneDrive sync libraries that are no longer associated with any active OneDrive account. Helps clean up after:

- User account changes
- OneDrive reconfigurations  
- SharePoint library unlinks
- Account migrations

### Detection Methods

The tool identifies potential orphaned folders by checking:

- 📁 **Folder naming patterns** - "Documents", "Doc Library", "Site", "SharePoint", etc.
- 🎨 **OneDrive icon markers** - desktop.ini files with OneDrive branding
- ☁️ **Cloud file indicators** - Files On-Demand reparse points

## 🚀 Installation & Usage

### Option 1: Run from Python

1. **Install Python 3.7+** from [python.org](https://python.org)
2. **Download this tool**
3. **Double-click** `run_orphan_finder.bat`
   
   Or run directly:
   ```batch
   python sharepoint_orphan_finder.py
   ```

### Option 2: Build Standalone EXE

```batch
# Install PyInstaller
pip install pyinstaller

# Build executable
pyinstaller --onefile --windowed --name "SharePointOrphanFinder" sharepoint_orphan_finder.py

# Find executable in dist/ folder
```

## 🖥️ Interface

```
┌─────────────────────────────────────────────────────────────────────┐
│  🔍 SharePoint/OneDrive Orphan Finder                                │
├─────────────────────────────────────────────────────────────────────┤
│  Configuration                                                       │
│  Extra Paths (comma-separated): [                                  ] │
│  Output Folder: [C:\Users\...\Documents] [Browse]                  │
├─────────────────────────────────────────────────────────────────────┤
│  Actions                                                             │
│  [🔍 Start Scan] [💾 Export CSV] [📁 Open Output Folder]           │
│  [━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━] 100%                              │
│  Ready to scan                                                       │
├─────────────────────────────────────────────────────────────────────┤
│  Scan Results                                                        │
│  ┌─────────────────────────────────────────────────────────────────┐│
│  │ Folder Name │ Path        │ Active │ Icon │ Cloud │ Size │... ││
│  │ Documents   │ C:\Users\...│   No   │ Yes  │  Yes  │ 2.5  │... ││
│  │ Site-Lib    │ C:\Users\...│   No   │ Yes  │  No   │ 0.8  │... ││
│  └─────────────────────────────────────────────────────────────────┘│
│  Total folders: 2    Orphaned: 2    Active: 0                        │
├─────────────────────────────────────────────────────────────────────┤
│  Activity Log                                                        │
│  [12:34:56] Gathering active OneDrive mount points...               │
│  [12:34:57] Found 1 active mount point(s)                           │
│  [12:34:58] Scanning for candidate folders...                       │
│  [12:35:00] Found 2 candidate folder(s)                             │
│                                                                     │
│  [📋 Copy] [🗑️ Clear]                                               │
└─────────────────────────────────────────────────────────────────────┘
```

## 📋 Features

### 🔧 Core Functions
- **Start Scan** - Scans for orphaned sync folders
- **Export CSV** - Saves results to a CSV report
- **Open Output Folder** - Quick access to save location

### 🔍 Detection Indicators
| Column | Description |
|--------|-------------|
| **Active** | Currently tied to an active OneDrive account |
| **OneDrive Icon** | Has OneDrive branding in desktop.ini |
| **Cloud Files** | Contains Files On-Demand cloud placeholders |
| **Size (GB)** | Approximate folder size |
| **Recommendation** | Action suggestion based on findings |

### 🎨 Visual Indicators
- 🟥 **Red background** - Likely orphaned folders (verify before deleting)
- 🟩 **Green background** - Active OneDrive folders (safe)
- ⬜ **White** - Local folders (not sync roots)

### 📊 Export Features
- **CSV Export** with all detection details
- **Timestamped filenames** for tracking
- **Custom output location**

## 📊 Understanding Results

### Status Tags

| Status | Meaning | Action |
|--------|---------|--------|
| **Active** | Currently syncing with OneDrive | Keep - do not delete |
| **Likely orphaned** | Former sync folder, not active | Verify contents, then archive/delete |
| **Local folder** | Regular folder, not a sync root | Review normally |

### Example Scenarios

**Scenario 1: Orphaned SharePoint Library**
```
Name: "Project Documents - Contoso"
Active: No
OneDrive Icon: Yes
Cloud Files: Yes
Recommendation: Likely orphaned - Verify and consider archiving
```
→ This was a SharePoint library that's no longer synced. Safe to remove after verification.

**Scenario 2: Active Personal OneDrive**
```
Name: "OneDrive - Personal"
Active: Yes
OneDrive Icon: Yes
Cloud Files: Yes
Recommendation: Active - Tied to current OneDrive root
```
→ Currently syncing. Do not delete.

## ⚠️ Important Warnings

### Before Deleting Anything:
1. **Verify the folder contents** - Make sure you don't need the files
2. **Check if files are available online** - Some may only exist locally
3. **Back up important data** - Always backup before bulk deletion
4. **Test with one folder first** - Verify the detection is accurate

### The Tool Does NOT:
- ❌ Delete any files automatically
- ❌ Modify your OneDrive configuration
- ❌ Upload data anywhere
- ❌ Require internet access

## 🐛 Troubleshooting

### "Python not found"
Install Python 3.7+ from [python.org](https://python.org) and check "Add Python to PATH"

### Scan finds no folders
- Make sure you have OneDrive installed (even if not currently syncing)
- Try adding extra paths in the configuration
- Check that the folders exist and are accessible

### False positives
- Some folders may be misidentified
- Always verify before deleting
- Look at "Inside Active OneDrive" column - if Yes, it's definitely active

### Permission errors
- Run as Administrator for best results
- Some folders may be protected by system permissions

## 🔧 Technical Details

### Scanning Algorithm
1. **Discover active mounts** - Finds all OneDrive sync roots
2. **Scan directories** - Checks User Profile and OneDrive folders (1-2 levels deep)
3. **Heuristic matching** - Identifies potential sync folders by:
   - Name patterns (Documents, Site, Library, SharePoint)
   - desktop.ini OneDrive markers
   - Cloud file attributes
4. **Status classification** - Determines if folder is active, orphaned, or local

### Architecture
- **GUI Framework:** Python tkinter (standard library)
- **File Operations:** os, pathlib modules
- **CSV Export:** csv module
- **Threading:** Background scanning for UI responsiveness

### No External Dependencies
Uses only Python standard library - no pip installs required.

## 📄 Files

```
sharepoint-orphan-finder/
├── sharepoint_orphan_finder.py  # Main GUI application (619 lines)
├── run_orphan_finder.bat        # Windows launcher
├── requirements.txt             # Dependencies (none - stdlib only)
└── README.md                    # This documentation
```

## 🔄 How It Works

1. **Gather Mount Points** - Finds all active OneDrive sync locations
2. **Scan Directories** - Recursively checks User Profile and OneDrive paths
3. **Detect Indicators** - Looks for:
   - OneDrive naming conventions
   - desktop.ini branding files
   - Cloud file reparse points
4. **Classify Status** - Determines Active vs Orphaned vs Local
5. **Present Results** - Color-coded table with recommendations
6. **Export Report** - CSV for documentation or IT review

## 📝 CSV Report Format

```csv
Name,Path,Inside Active OneDrive,Has OneDrive Icon,Contains Cloud Files,Last Modified,Size GB,Suggestion
"Documents","C:\Users\...","No","Yes","Yes","2024-01-15","2.50","Likely orphaned - Verify and consider archiving or deleting"
"OneDrive - Personal","C:\Users\...","Yes","Yes","Yes","2024-02-20","15.30","Active - Tied to current OneDrive root"
```

## 🙏 Credits

Based on the PowerShell script by Kyle Baker.

Converted to Python GUI for easier use and better visualization.

## 📄 License

MIT License - Free to use and distribute.

## 🔗 Links

- **Repository:** https://github.com/kbaker827/sharepoint-orphan-finder
- **Issues:** https://github.com/kbaker827/sharepoint-orphan-finder/issues

---

**Clean up orphaned SharePoint sync folders with confidence! 🔍**
