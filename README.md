# DWV Weapon Variant Generator

GUI tool for adding weapons to existing variants in the Definitive Weapon Variants mod for Single Player Tarkov.

Easily add any weapon from your SPT installation to any existing variant type (Ultimate, Superior, Advanced, Niche, Baseline, Flawed, Meme). No manual JSON editing required!

## Features

- 🎯 **Simple GUI interface** - No command line or manual JSON editing needed
- 🔫 **Support for all 7 variant qualities** - Ultimate, Superior, Advanced, Niche, Baseline, Flawed, Meme
- 🔍 **Search functionality** - Quickly find weapons by name
- 💾 **Auto-save** - Directly modifies mod JSON files, ready after server restart

## Variant Qualities Supported

| Quality | Variants |
|---------|----------|
| **Ultimate** | Meta, Lapua, Overclocked & Automatic, Heavy Machine Gun, Anti-materiel rifle, Point & Click, Buckshot Launcher, Pay to Win, The Unheard Edition, 50Cal |
| **Superior** | Automatic, Marksman, Handy, Karabin Spetsialniy, Assault Rifle, Endless, Anti-materiel revolver, Black Market, Off-Meta |
| **Advanced** | Overclocked, Upgraded, Light Machine Gun, Shotgun, Unbreakable, Hypersonic, Sniper, Speedy, No-Bolt |
| **Niche** | Pocket-size, Rifle Grenade Launcher, Bombardier, Holster, Glass Cannon |
| **Baseline** | Modified, SMG, Close Quarters, 20/70, Shotgun-o-Revolver, World War II, FURY |
| **Flawed** | Panic, Control-Fire, Slowed, No-Scope, Quick-scope |
| **Meme** | Fullburst, Experimental, Slav "Thing", Freedom "Thing", Lawn Mower, Pistol, Desert, BFG-50, Laser Rifle, Converted |

## Installation

### Download
1. Go to [Releases](https://github.com/PacificIsland-SPT/DWV_Generator/releases)
2. Download the latest `DWV_Generator.exe`

**That's it!** All blacklist JSON files are already built into the executable. No additional downloads needed.

### Installation Location
⚠️ **IMPORTANT**: Place `DWV_Generator.exe` in the **same folder as `EscapeFromTarkov.exe`** (SPT root folder)

**Do NOT** put the generator in:
- ❌ `user/mods/`
- ❌ `BepInEx/Plugins/`
- ❌ Any subfolder inside SPT

## How to Use

1. **Launch the program** - Double-click `DWV_Generator.exe`
2. **Select mod path** - Click "Auto Detect" or manually browse to your `DefinitiveWeaponVariants` mod folder
3. **Choose quality** - Select variant quality (Ultimate, Superior, etc.)
4. **Choose variant** - Select specific variant (Meta, Lapua, Overclocked & Automatic, etc.)
5. **Select weapon** - Browse or search for weapon to add
6. **Add weapon** - Click "Add Selected Weapon" and confirm
7. **Restart SPT server** - Changes are applied after server restart

## Troubleshooting

### "Mod not found" error
- Click "Browse Folder" and manually select your `DefinitiveWeaponVariants` mod folder
- Typical path: `.../SPT/user/mods/DefinitiveWeaponVariants`
- Make sure the mod is properly installed

### Weapons not appearing in variant
- Make sure you restarted the SPT server after adding
- Check that the weapon exists in the mod's database

### Program won't start
- Make sure you have the latest version from Releases
- Try running as administrator
- Check if Windows Defender is blocking the file

## Future Plans
- 🛠️ **Built-in Blacklist Editor** - GUI for editing blacklist rules without touching JSON files
- 🎨 **Variant Creator** - Create your own custom weapon variants directly from the tool
- 🔄 **Batch Operations** - Add multiple weapons to variants at once
- 🌐 **More Languages** - Full localization support for different languages
- 📦 **Export/Import** - Share custom weapon lists between users
- 🎯 **Variant Presets** - Save and load your favorite weapon-variant combinations
- 🔫 **Modded Weapons Support** - Compatibility with custom weapons from other SPT mods
- 🖥️ **Improved Interface** - Enhanced UI with better navigation, filtering, and visual feedback

## Credits
- Szonszczyk - Creator of Definitive Weapon Variants mod
