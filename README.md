# DFRedNightVision

A small C# mod for **7 Days to Die**, intended for a Darkness Falls setup that uses the `dfRedNV` player custom variable.

Despite the historical name, the current implementation adds a **white point light**, not a red screen overlay. The light follows the main camera and is enabled when the local player's `dfRedNV` value is greater than `0.5`.

- Range: 8 Unity units
- Intensity: 0.35
- No shadows
- Reattaches when the main camera changes

This mod only reads `dfRedNV`; it does not provide items, buffs, or a keybinding to set it. **You need the corresponding game/mod configuration that controls that variable**; installing this DLL alone does not enable night vision.

## Compatibility

The prebuilt release is built against a local **7 Days to Die V1.2 / Darkness Falls 6.0.0.20** installation (as identified by its DF core metadata). A successful build is not a claim of in-game validation or support for every DF release. Newer vanilla versions, including V3, are unverified and unsupported by this repository. For other installations, build against their own assemblies and verify compatibility.

## Download and install (no build required)

1. Download **`DFRedNightVision-v0.1.0.zip`** from [GitHub Releases](https://github.com/maciekk/DFRedNightVision/releases/latest). GitHub's automatic **Source code** archives are not installable mods.
2. Close the game and remove any older installation of this mod.
3. Extract the ZIP into the game's applicable `Mods` directory. The resulting layout should be `Mods/DFRedNightVision/ModInfo.xml` and `Mods/DFRedNightVision/DFRedNightVision.dll`, without an extra nested folder.
4. Launch with **Easy Anti-Cheat disabled**; this is a DLL mod. Ensure your setup controls the `dfRedNV` variable as described above.

Install on the client, not a dedicated server. A `.zip.sha256` checksum is provided alongside the ZIP. On Linux, download both files into the same directory and run `sha256sum -c DFRedNightVision-v0.1.0.zip.sha256`.

## Build from source

Requires a .NET SDK capable of building .NET Framework 4.8 projects, .NET Framework 4.8 reference assemblies (restored by modern SDKs when needed), and a local game installation with the required managed DLLs.

```sh
dotnet build -c Release -p:GameDir="/path/to/7 Days To Die"
```

If your installation has a different directory layout, specify the managed directory directly:

```sh
dotnet build -c Release -p:GameManagedDir="/path/to/7DaysToDie_Data/Managed"
```

The build references `Assembly-CSharp.dll`, `UnityEngine.CoreModule.dll`, `UnityEngine.IMGUIModule.dll`, and `LogLibrary.dll` from your installation. These proprietary dependencies are not included in this repository or copied to the output.

Output: `bin/Release/net48/DFRedNightVision.dll` and `ModInfo.xml`.

### Install a local build

1. Build against the game/mod installation you intend to use.
2. Create a `DFRedNightVision` folder inside the game's applicable `Mods` directory.
3. Copy `DFRedNightVision.dll` and `ModInfo.xml` from the build output into that folder.
4. Launch the game with **Easy Anti-Cheat disabled**; this is a DLL mod.

Install on the client that needs the effect. This implementation relies on a local player and camera, not a dedicated server. Look for `[DFRedNightVision]` messages in the game log to check initialization and activation.

To remove the mod, close the game and delete its `Mods/DFRedNightVision` folder.

## Package a release

Requires Python 3.9+ and the build dependencies above. From the repository root:

```sh
python3 tools/package_release.py --game-dir="/path/to/7 Days To Die"
```

For a custom layout, use `--game-managed-dir="/path/to/7DaysToDie_Data/Managed"` instead. The script always builds Release first, validates version metadata, then writes `dist/DFRedNightVision-v0.1.0.zip` and its SHA-256 checksum.

The ZIP contains a single `DFRedNightVision/` folder with the DLL, `ModInfo.xml`, README, and GPL license. An explicit allowlist excludes game/Unity assemblies, debug symbols, and build intermediates. `dist/` is ignored by Git: publish the ZIP and checksum as **GitHub Release attachments**, not commits. Source remains available at each release's tag.

For a new release, update the version in `ModInfo.xml` and the examples in this README, run the tests and packaging command, commit, and tag that commit as `v<version>`. Attach the ZIP and checksum to the matching GitHub Release.

Packaging tests (no game installation required):

```sh
python3 -m unittest discover -s tests -v
```

## License

The mod source is licensed under **GPL-3.0-only**. See [LICENSE](LICENSE).

7 Days to Die, Darkness Falls, Unity, and their assemblies remain subject to their respective licenses. They are not covered by this project's license. This is an unofficial project.
