# Non-Privileged System App Mode (`SunCamSystem`)

Installs **SunCam** (`Based on Hasli GCam · by @sid_imp`) as a non-privileged system app at `/system/app/SunCamSystem/` so it coexists cleanly alongside LineageOS **Aperture** (`LineageApertureResTarget`).

Fetch the signed APK with one command (no `apktool`, Java, or LMC base APK needed):
```bash
./vendor/nothing/tetris-gcam/tools/fetch_apk.sh --mode system
```

Then inherit in `device/nothing/Tetris/lineage_Tetris.mk`:
```makefile
TETRIS_GCAM_MODE := system
# Optional: set true to remove LineageOS Aperture, Camera2, Snap, GCamGO, etc.
TETRIS_GCAM_OVERRIDE_STOCK := false
$(call inherit-product-if-exists, vendor/nothing/tetris-gcam/tetris-gcam.mk)
```

*(For maintainers who want to rebuild `SunCam.apk` from upstream `LMC8.4_R18F1.apk`, use `./tools/build_for_rom.sh --base /path/to/LMC8.4_R18F1.apk --mode system`.)*
