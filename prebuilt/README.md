# Prebuilt Privileged Mode (`SunCam`)

Installs **SunCam** (`Based on Hasli GCam · by @sid_imp`) as a privileged product app at `/product/priv-app/SunCam/` with `privapp-permissions-tetris-gcam.xml` and Doze exemption (`tetris-gcam-sysconfig.xml`).

Fetch the signed APK with one command (no `apktool`, Java, or LMC base APK needed):
```bash
./vendor/nothing/tetris-gcam/tools/fetch_apk.sh --mode prebuilt
```

Then inherit in `device/nothing/Tetris/lineage_Tetris.mk`:
```makefile
TETRIS_GCAM_MODE := prebuilt
# Optional: set false to keep Aperture/Camera2 installed alongside SunCam
TETRIS_GCAM_OVERRIDE_STOCK := true
$(call inherit-product-if-exists, vendor/nothing/tetris-gcam/tetris-gcam.mk)
```
