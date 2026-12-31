#!/usr/bin/env python3
"""
SunCam — CMF Phone 1 (Tetris / MT6878) Reproducible GCam Patcher & Minifier (v1.0)
Base: LMC 8.4 R18F1 (com.google.android.GoogleCameraEngR18F1, arm64-v8a)

Applies all CMF Phone 1 patches directly inside the APK so it works out of the box
on any custom ROM (LineageOS, crDroid, Evolution X, PixelOS, etc.):

  1. Branding: App name -> "SunCam", official Pixel Camera adaptive icon & splash screen.
     Removes all "LMC by Hasli" logos, splash assets, Telegram links, and third-party ads.
  2. Clean UI & Settings:
       - Hides viewfinder clutter (3-dot, mode pill, aperture, OIS, oneshot, astro, 9 toggles).
       - Removes Developer Settings, About modification/Hasli menu, and dead AUX lens menu.
       - Silences all tab-switch warnings, tooltips, and Night Sight popup.
  3. MediaTek MT6878 vendor session keys (com.TetrisMtkKeys hooked into Lluz):
       - Video (Ljrl.c): eismode=1, previeweis=1; 60fps adds hfpsMode=1, fps=[60,60], perf=1;
         <=30fps uses hfpsMode=0, videoAinrModes=1.
       - Photo/Portrait/Night (Ljrl.b,g,h,l,m): previeweis=1, perf=1, JPEG_QUALITY=99
         (no insensorzoomEnableHints=1 -> 0 RemosaicProvider spam; no hfpsMode=1 -> no double reconfig).
       - Slow Motion (Ljrl.f) / Time Lapse (Ljrl.n) / other modes: UNTOUCHED so camerahalserver
         never aborts with Unknown sensorMode Suggest(-1) on 1/8x (240 fps)!
  4. Default Video = 1080p @ 60 fps (4K also preset to 60 fps).
  5. Crisp 1080p/768p viewfinder (pref_vfres_key=1, up from 480p), steady 30 fps preview (rear+front),
     Motion Photo & live Lens OFF, 6s AF hold, Motion AF, IMX882 focus range 10.0, fast ZSL (8/7).
  6. Balanced natural skin tones, depth & portrait: Pixel 6 (oriole), Pixel 4 AWB (4/5),
     Standard CT (0), HDR region 60.0 (8), satCCT 1.05 (R=0.96,G=1.01,B=1.02) rear &
     1.04 (R=0.97,G=1.00,B=1.02) front, Dynamic Depth Portrait ON, JPEG 99%,
     IMX766_2/IMX616 noise models, maxAnalogSensitivity 4480/1600, RAW16, Hexagon OFF.
  7. Minifies APK by stripping Speech Enhancer assets/JNI, unused Portrait Relighting nets
     (keeps Portrait cutout/bokeh intact), dead obfuscated blobs, Hexagon stub, licenses text,
     and LMC/Hasli drawables.

Usage:
  python3 tools/patch_gcam.py --input base/LMC8.4_R18F1.apk --output out/SunCam.apk
"""

import argparse
import os
import re
import shutil
import subprocess


TETRIS_MTK_KEYS_SMALI = r""".class public Lcom/TetrisMtkKeys;
.super Ljava/lang/Object;


# direct methods
.method public constructor <init>()V
    .locals 0

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method

.method public static isVideoMode()Z
    .locals 2

    sget-object v0, Lcom/Helper;->sModeTo:Ljrl;

    sget-object v1, Ljrl;->c:Ljrl;

    if-ne v0, v1, :cond_0

    const/4 v0, 0x1

    return v0

    :cond_0
    const/4 v0, 0x0

    return v0
.end method

.method public static isPhotoMode()Z
    .locals 2

    sget-object v0, Lcom/Helper;->sModeTo:Ljrl;

    sget-object v1, Ljrl;->b:Ljrl;

    if-eq v0, v1, :cond_yes

    sget-object v1, Ljrl;->g:Ljrl;

    if-eq v0, v1, :cond_yes

    sget-object v1, Ljrl;->h:Ljrl;

    if-eq v0, v1, :cond_yes

    sget-object v1, Ljrl;->l:Ljrl;

    if-eq v0, v1, :cond_yes

    sget-object v1, Ljrl;->m:Ljrl;

    if-eq v0, v1, :cond_yes

    const/4 v0, 0x0

    return v0

    :cond_yes
    const/4 v0, 0x1

    return v0
.end method

.method public static isVideo60Fps()Z
    .locals 3

    invoke-static {}, Lcom/TetrisMtkKeys;->isVideoMode()Z

    move-result v0

    const/4 v1, 0x0

    if-nez v0, :cond_0

    return v1

    :cond_0
    :try_start_0
    const-string v0, "pref_video_resolution"

    invoke-static {v0}, Lcom/Fix/Pref;->getStringValue(Ljava/lang/String;)Ljava/lang/String;

    move-result-object v0

    const-string v2, "RES_2160P"

    invoke-virtual {v2, v0}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v0

    if-eqz v0, :cond_1

    const-string v0, "pref_video_fps_4k_key"

    goto :goto_0

    :cond_1
    const-string v0, "pref_video_fps_p2018_key"

    :goto_0
    invoke-static {v0}, Lcom/Fix/Pref;->getStringValue(Ljava/lang/String;)Ljava/lang/String;

    move-result-object v0

    const-string v2, "FPS_60"

    invoke-virtual {v2, v0}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v0
    :try_end_0
    .catchall {:try_start_0 .. :try_end_0} :catchall_0

    return v0

    :catchall_0
    return v1
.end method

.method public static setIntArrayKey(Landroid/hardware/camera2/CaptureRequest$Builder;Ljava/lang/String;I)V
    .locals 3

    :try_start_0
    new-instance v0, Landroid/hardware/camera2/CaptureRequest$Key;

    const-class v1, [I

    invoke-direct {v0, p1, v1}, Landroid/hardware/camera2/CaptureRequest$Key;-><init>(Ljava/lang/String;Ljava/lang/Class;)V

    const/4 v1, 0x1

    new-array v1, v1, [I

    const/4 v2, 0x0

    aput p2, v1, v2

    invoke-virtual {p0, v0, v1}, Landroid/hardware/camera2/CaptureRequest$Builder;->set(Landroid/hardware/camera2/CaptureRequest$Key;Ljava/lang/Object;)V
    :try_end_0
    .catchall {:try_start_0 .. :try_end_0} :catchall_0

    return-void

    :catchall_0
    move-exception v0

    const-string v1, "TetrisMTK"

    invoke-virtual {v0}, Ljava/lang/Throwable;->getMessage()Ljava/lang/String;

    move-result-object v0

    if-eqz v0, :cond_0

    invoke-static {v1, v0}, Landroid/util/Log;->w(Ljava/lang/String;Ljava/lang/String;)I

    :cond_0
    return-void
.end method

.method public static filterValue(Landroid/hardware/camera2/CaptureRequest$Key;Ljava/lang/Object;)Ljava/lang/Object;
    .locals 2

    if-eqz p0, :cond_0

    if-eqz p1, :cond_0

    :try_start_0
    sget-object v0, Landroid/hardware/camera2/CaptureRequest;->CONTROL_AE_TARGET_FPS_RANGE:Landroid/hardware/camera2/CaptureRequest$Key;

    invoke-virtual {p0, v0}, Landroid/hardware/camera2/CaptureRequest$Key;->equals(Ljava/lang/Object;)Z

    move-result v0

    if-eqz v0, :cond_af

    invoke-static {}, Lcom/TetrisMtkKeys;->isVideo60Fps()Z

    move-result v0

    if-eqz v0, :cond_0

    const/16 v0, 0x3c

    invoke-static {v0}, Ljava/lang/Integer;->valueOf(I)Ljava/lang/Integer;

    move-result-object v0

    new-instance v1, Landroid/util/Range;

    invoke-direct {v1, v0, v0}, Landroid/util/Range;-><init>(Ljava/lang/Comparable;Ljava/lang/Comparable;)V

    return-object v1

    :cond_af
    sget-object v0, Landroid/hardware/camera2/CaptureRequest;->CONTROL_AF_MODE:Landroid/hardware/camera2/CaptureRequest$Key;

    invoke-virtual {p0, v0}, Landroid/hardware/camera2/CaptureRequest$Key;->equals(Ljava/lang/Object;)Z

    move-result v0

    if-eqz v0, :cond_0

    invoke-static {}, Lcom/TetrisMtkKeys;->isVideoMode()Z

    move-result v0

    if-eqz v0, :cond_0

    instance-of v0, p1, Ljava/lang/Integer;

    if-eqz v0, :cond_0

    move-object v0, p1

    check-cast v0, Ljava/lang/Integer;

    invoke-virtual {v0}, Ljava/lang/Integer;->intValue()I

    move-result v0

    const/4 v1, 0x4

    if-ne v0, v1, :cond_0

    const/4 v0, 0x3

    invoke-static {v0}, Ljava/lang/Integer;->valueOf(I)Ljava/lang/Integer;

    move-result-object v0
    :try_end_0
    .catchall {:try_start_0 .. :try_end_0} :catchall_0

    return-object v0

    :catchall_0
    :cond_0
    return-object p1
.end method

.method public static apply(Landroid/hardware/camera2/CaptureRequest$Builder;)V
    .locals 5

    if-nez p0, :cond_0

    return-void

    :cond_0
    :try_start_0
    invoke-static {}, Lcom/TetrisMtkKeys;->isVideoMode()Z

    move-result v0

    const/4 v1, 0x1

    const-string v2, "TetrisMTK"

    if-eqz v0, :cond_2

    const-string v0, "com.mediatek.eisfeature.eismode"

    invoke-static {p0, v0, v1}, Lcom/TetrisMtkKeys;->setIntArrayKey(Landroid/hardware/camera2/CaptureRequest$Builder;Ljava/lang/String;I)V

    const-string v0, "com.mediatek.eisfeature.previeweis"

    invoke-static {p0, v0, v1}, Lcom/TetrisMtkKeys;->setIntArrayKey(Landroid/hardware/camera2/CaptureRequest$Builder;Ljava/lang/String;I)V

    invoke-static {}, Lcom/TetrisMtkKeys;->isVideo60Fps()Z

    move-result v0

    if-eqz v0, :cond_1

    const-string v0, "com.mediatek.streamingfeature.hfpsMode"

    invoke-static {p0, v0, v1}, Lcom/TetrisMtkKeys;->setIntArrayKey(Landroid/hardware/camera2/CaptureRequest$Builder;Ljava/lang/String;I)V

    const-string v0, "com.mediatek.control.capture.performance.optimal.mode"

    invoke-static {p0, v0, v1}, Lcom/TetrisMtkKeys;->setIntArrayKey(Landroid/hardware/camera2/CaptureRequest$Builder;Ljava/lang/String;I)V

    const/16 v0, 0x3c

    invoke-static {v0}, Ljava/lang/Integer;->valueOf(I)Ljava/lang/Integer;

    move-result-object v0

    new-instance v3, Landroid/util/Range;

    invoke-direct {v3, v0, v0}, Landroid/util/Range;-><init>(Ljava/lang/Comparable;Ljava/lang/Comparable;)V

    sget-object v4, Landroid/hardware/camera2/CaptureRequest;->CONTROL_AE_TARGET_FPS_RANGE:Landroid/hardware/camera2/CaptureRequest$Key;

    invoke-virtual {p0, v4, v3}, Landroid/hardware/camera2/CaptureRequest$Builder;->set(Landroid/hardware/camera2/CaptureRequest$Key;Ljava/lang/Object;)V

    const-string v0, "VIDEO 60fps: hfpsMode=1 fps=[60,60] eis=1 perf=1"

    invoke-static {v2, v0}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I

    return-void

    :cond_1
    const-string v0, "com.mediatek.streamingfeature.hfpsMode"

    const/4 v3, 0x0

    invoke-static {p0, v0, v3}, Lcom/TetrisMtkKeys;->setIntArrayKey(Landroid/hardware/camera2/CaptureRequest$Builder;Ljava/lang/String;I)V

    const-string v0, "com.mediatek.videoainrfeature.videoAinrModes"

    invoke-static {p0, v0, v1}, Lcom/TetrisMtkKeys;->setIntArrayKey(Landroid/hardware/camera2/CaptureRequest$Builder;Ljava/lang/String;I)V

    const-string v0, "VIDEO <=30fps: hfpsMode=0 videoAinr=1 eis=1"

    invoke-static {v2, v0}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I

    return-void

    :cond_2
    # Only apply Photo keys to still-photo modes (PHOTO, PORTRAIT, IMAGE_INTENT, MOTION_BLUR, LONG_EXPOSURE).
    # Leave SLOW_MOTION (Ljrl.f), TIME_LAPSE (Ljrl.n), VIDEO_INTENT (Ljrl.i), etc. UNTOUCHED so
    # MediaTek camerahalserver never aborts with Unknown sensorMode Suggest(-1) on 1/8x (240 fps)!
    invoke-static {}, Lcom/TetrisMtkKeys;->isPhotoMode()Z

    move-result v0

    if-nez v0, :cond_photo

    return-void

    :cond_photo
    # Verified MT6878 Photo/Portrait/Night keys:
    # - eismode=1 + previeweis=1 + performance.optimal.mode=1 + JPEG_QUALITY=99 (4.55% tab-switch jank!)
    # - NO insensorzoomEnableHints=1 (eliminates 30x/sec RemosaicProvider spam)
    # - NO forceSensorMode=3 / hfpsMode=1 (4000x3000 RAW16 forces sensorMode:0@30; forcing 3 slows P1Node 30ms->51ms)
    const-string v0, "com.mediatek.eisfeature.eismode"

    invoke-static {p0, v0, v1}, Lcom/TetrisMtkKeys;->setIntArrayKey(Landroid/hardware/camera2/CaptureRequest$Builder;Ljava/lang/String;I)V

    const-string v0, "com.mediatek.eisfeature.previeweis"

    invoke-static {p0, v0, v1}, Lcom/TetrisMtkKeys;->setIntArrayKey(Landroid/hardware/camera2/CaptureRequest$Builder;Ljava/lang/String;I)V

    const-string v0, "com.mediatek.control.capture.performance.optimal.mode"

    invoke-static {p0, v0, v1}, Lcom/TetrisMtkKeys;->setIntArrayKey(Landroid/hardware/camera2/CaptureRequest$Builder;Ljava/lang/String;I)V

    const/16 v0, 0x63

    invoke-static {v0}, Ljava/lang/Byte;->valueOf(B)Ljava/lang/Byte;

    move-result-object v0

    sget-object v3, Landroid/hardware/camera2/CaptureRequest;->JPEG_QUALITY:Landroid/hardware/camera2/CaptureRequest$Key;

    invoke-virtual {p0, v3, v0}, Landroid/hardware/camera2/CaptureRequest$Builder;->set(Landroid/hardware/camera2/CaptureRequest$Key;Ljava/lang/Object;)V
    :try_end_0
    .catchall {:try_start_0 .. :try_end_0} :catchall_0

    return-void

    :catchall_0
    return-void
.end method
"""

INIT_DEFAULTS = [
    # Hardware / MT6878 Compatibility
    ("pref_show_button_ois", "0"),
    ("pref_raw_key_main", "2"),
    ("pref_raw_key_front", "2"),
    ("pref_camera_raw_output_option_available_key", "1"),
    ("pref_camera_picturesize_front_key", "2320x1744"),
    # Default Video: 1080p @ 60 fps (4K also preset to 60 fps)
    ("pref_video_resolution", "RES_1080P"),
    ("pref_video_fps_p2018_key", "FPS_60"),
    ("pref_video_fps_4k_key", "FPS_60"),
    # Pure Official Pixel Camera Viewfinder
    ("pref_show_button_tf", "0"),
    ("pref_show_button_af", "0"),
    ("pref_show_button_expslide", "0"),
    ("pref_show_button_aperture", "0"),
    ("pref_show_button_upscale", "0"),
    ("pref_show_button_pro", "0"),
    ("pref_show_button_hdrnet", "0"),
    ("pref_show_button_pat", "0"),
    ("pref_show_buttons_key", "0"),
    # Zero Tab-Switch Warnings / Tooltips / Education Popups
    ("perf_has_run_first_education", "1"),
    ("perf_has_run_second_education", "1"),
    ("pref_has_shown_longp_education", "1"),
    ("pref_has_checked_dual_ev_brightness", "1"),
    ("pref_has_checked_dual_ev_shadow", "1"),
    ("pref_has_checked_lasagna_mode", "1"),
    ("pref_has_checked_tiara_mode", "1"),
    ("pref_has_checked_cheetah_mode", "1"),
    ("pref_has_checked_ornament_mode", "1"),
    ("pref_has_checked_measure_mode", "1"),
    ("pref_has_checked_lens_mode", "1"),
    ("pref_first_time_video_stab_tooltip", "1"),
    ("pref_video_stab_button_untouched_count", "99"),
    ("pref_camera_coach_key", "0"),
    ("pref_camera_advice_settings", "0"),
    ("pref_double_tap_launch_edu_count", "99"),
    # Best Focus + Smooth Steady 30 fps Viewfinder (rear + front) + Low CPU Overhead
    # (pref_vfres_key=0 stays locked at 29.90 fps / max=34 ms; 1 dropped to 26.5 fps / max=69 ms on MT6878 NV21)
    ("pref_vfres_key", "0"),
    ("pref_micro_mode", "0"),
    ("pref_camera_enable_iris", "0"),
    ("pref_track_focus_key", "1"),
    ("pref_focus_lock_time_key", "8"),
    ("pref_max_focus_value_key", "10.0"),
    ("pref_af_mode_back", "0"),
    ("pref_vffps_key", "1"),
    ("pref_vffps_low_key", "30"),
    ("pref_vffps_high_key", "30"),
    ("pref_vffps_key_front", "1"),
    ("pref_vffps_low_key_front", "30"),
    ("pref_vffps_high_key_front", "30"),
    # Fast shutter + sharp multi-frame HDR+ (SunCam v1.0)
    # Note: Wiener merge (0) kept because SABRE merge (1) crashes libgcastartup.so on MT6878 IMX882 RAW10
    ("pref_disable_front_lib_key", "1"),
    ("pref_zsl_burstfix_key", "1"),
    ("pref_zsl_frames_key", "9"),
    ("pref_zsl_frames_key_front", "7"),
    ("pref_frames_hdr_key", "15"),
    ("pref_frames_hdr_key_front", "12"),
    ("pref_sabre_key_main", "0"),
    ("pref_merge_key_main", "0"),
    ("pref_sabre_key_front", "0"),
    ("pref_merge_key_front", "0"),
    # Real-Tone dark/brown skin tones, deeper DR (35.0), vivid balanced colors, depth & portrait light (IMX882 + GC16B3C)
    ("pref_enable_patcher_key", "0"),
    ("pref_exposure_portrait_option_available_key", "0"),
    ("pref_model_key", "14"),
    ("pref_model_key_front", "14"),
    ("pref_awb_key", "4"),
    ("pref_awb_key_front", "5"),
    ("pref_color_transform_key", "0"),
    ("pref_color_transform_key_front", "0"),
    ("pref_hdrregion_key", "6"),
    ("pref_hdrregion_key_front", "6"),
    ("pref_camera_dynamic_depth_enabled_key", "1"),
    ("pref_qjpg_key", "99"),
    ("pref_manual_iso_noise_key", "4480"),
    ("pref_manual_iso_noise_key_front", "1600"),
    ("pref_noise_model_key", "86"),
    ("pref_noise_model_key_front", "104"),
    ("pref_satCCT_key", "1.11"),
    ("pref_satCCT_R_key", "1.04"),
    ("pref_satCCT_G_key", "1.00"),
    ("pref_satCCT_B_key", "1.01"),
    ("pref_satCCT_key_front", "1.07"),
    ("pref_satCCT_R_key_front", "1.03"),
    ("pref_satCCT_G_key_front", "1.00"),
    ("pref_satCCT_B_key_front", "1.00"),
]


def replace_xml_default(text: str, key: str, new_default: str) -> tuple[str, int]:
    pat = re.compile(rf'(<[^>]*\bandroid:key="{re.escape(key)}"[^>]*\bandroid:defaultValue=")([^"]*)(")')
    text, n = pat.subn(rf"\g<1>{new_default}\g<3>", text)
    if n == 0:
        pat2 = re.compile(rf'(<[^>]*\bandroid:defaultValue=")([^"]*)("[^>]*\bandroid:key="{re.escape(key)}"[^>]*>)')
        text, n = pat2.subn(rf"\g<1>{new_default}\g<3>", text)
    return text, n


def apply_patches(dec_dir: str, slim: bool = True, icon_dir: str = "") -> None:
    print("[patch] Applying SunCam patches for CMF Phone 1 (Tetris / MT6878)...")

    # 1. Branding -> "SunCam"
    man = os.path.join(dec_dir, "AndroidManifest.xml")
    if os.path.exists(man):
        m = open(man, "r", encoding="utf-8").read()
        m = re.sub(r'android:label="(?:LMC8\.4|Camera|SidCam|SunBreathing Cam)"', 'android:label="SunCam"', m)
        open(man, "w", encoding="utf-8").write(m)
        print("  [ok] AndroidManifest.xml: android:label -> SunCam")

    strings = os.path.join(dec_dir, "res", "values", "strings.xml")
    if os.path.exists(strings):
        s = open(strings, "r", encoding="utf-8").read()
        s = re.sub(r'(<string name="app_name">)[^<]*(</string>)', r"\g<1>SunCam\g<2>", s)
        open(strings, "w", encoding="utf-8").write(s)
        print("  [ok] res/values/strings.xml: app_name -> SunCam")

    # 1b. Optional official Pixel Camera icon override
    if icon_dir and os.path.isdir(icon_dir):
        for dpi in os.listdir(icon_dir):
            src_sub = os.path.join(icon_dir, dpi)
            dst_sub = os.path.join(dec_dir, "res", dpi)
            if os.path.isdir(src_sub) and os.path.isdir(dst_sub):
                for fn in os.listdir(src_sub):
                    shutil.copy2(os.path.join(src_sub, fn), os.path.join(dst_sub, fn))
        print(f"  [ok] Applied icons from {icon_dir}")

    # 2. Declutter viewfinder (official Pixel Camera look)
    omc = os.path.join(dec_dir, "res", "layout", "options_menu_container.xml")
    if os.path.exists(omc):
        o = open(omc, "r", encoding="utf-8").read()
        for vid in ("OpenButtonListLeft", "OpenButtonListRight", "buttonaperture",
                    "buttonois", "toggle_oneshot", "toggle_astro"):
            pat = f'android:id="@id/{vid}"'
            if pat in o and f'{pat} android:visibility="gone"' not in o:
                o = o.replace(pat, f'{pat} android:visibility="gone"')
        # Remove the old awkward floating Leica row outside the options card (now placed mirrored to Auto Night Sight)
        o = re.sub(
            r'\s*<LinearLayout[^>]*>\s*<TextView[^>]*Look\s*·\s*Natural\s*/\s*Leica[^>]*/>\s*<MC\.UI\.Button\.Leica[^>]*/>\s*</LinearLayout>',
            "",
            o,
        )
        open(omc, "w", encoding="utf-8").write(o)
        print("  [ok] options_menu_container.xml: clutter icons hidden (clean official dropdown)")

    # 3. Disable Hexagon DSP in com/Nokia.smali
    nokia = os.path.join(dec_dir, "smali", "com", "Nokia.smali")
    if os.path.exists(nokia):
        src = open(nokia, "r", encoding="utf-8").read()
        old = 'const-string v0, "pref_hexagon_key"\n\n    const-string v4, "1"'
        new = 'const-string v0, "pref_hexagon_key"\n\n    const-string v4, "0"'
        if old in src:
            open(nokia, "w", encoding="utf-8").write(src.replace(old, new, 1))
            print("  [ok] smali/com/Nokia.smali: pref_hexagon_key -> 0")

    # 4. First-launch defaults in smali_classes2/com/AGC.smali (initMenuValue)
    agc = os.path.join(dec_dir, "smali_classes2", "com", "AGC.smali")
    if os.path.exists(agc):
        src = open(agc, "r", encoding="utf-8").read()
        marker = "# TETRIS_CMFP1_DEFAULTS"
        hex_old = (
            'const-string v1, "pref_hexagon_key"\n\n'
            '    invoke-interface {v0, v1}, Landroid/content/SharedPreferences;->contains(Ljava/lang/String;)Z\n\n'
            '    move-result v0\n\n'
            '    if-nez v0, :cond_1\n\n'
            '    invoke-static {v1, v2}, Lcom/Fix/Pref;->setMenuValue(Ljava/lang/String;I)V'
        )
        hex_new = (
            'const-string v1, "pref_hexagon_key"\n\n'
            '    invoke-interface {v0, v1}, Landroid/content/SharedPreferences;->contains(Ljava/lang/String;)Z\n\n'
            '    move-result v0\n\n'
            '    const/4 v3, 0x0\n\n'
            '    if-nez v0, :cond_1\n\n'
            '    invoke-static {v1, v3}, Lcom/Fix/Pref;->setMenuValue(Ljava/lang/String;I)V'
        )
        if hex_old in src:
            src = src.replace(hex_old, hex_new, 1)

        blocks = [marker]
        for idx, (k, v) in enumerate(INIT_DEFAULTS):
            lbl = f":cond_v5_{idx}"
            blocks.append(
                f'    invoke-static {{}}, Lcom/Fix/Pref;->getSharedPreferences()Landroid/content/SharedPreferences;\n'
                f'    move-result-object v0\n'
                f'    const-string v1, "{k}"\n'
                f'    invoke-interface {{v0, v1}}, Landroid/content/SharedPreferences;->contains(Ljava/lang/String;)Z\n'
                f'    move-result v0\n'
                f'    if-nez v0, {lbl}\n'
                f'    const-string v2, "{v}"\n'
                f'    invoke-static {{v1, v2}}, Lcom/Fix/Pref;->setMenuValue(Ljava/lang/String;Ljava/lang/String;)V\n'
                f'    {lbl}'
            )
        # Silence Night Sight toggle tooltip (int pref, NOT string!)
        blocks.append(
            '    invoke-static {}, Lcom/Fix/Pref;->getSharedPreferences()Landroid/content/SharedPreferences;\n'
            '    move-result-object v0\n'
            '    const-string v1, "tooltip_impression_count_for_catshark_toggle_tooltip"\n'
            '    invoke-interface {v0, v1}, Landroid/content/SharedPreferences;->contains(Ljava/lang/String;)Z\n'
            '    move-result v2\n'
            '    if-nez v2, :cond_v6_tip\n'
            '    invoke-interface {v0}, Landroid/content/SharedPreferences;->edit()Landroid/content/SharedPreferences$Editor;\n'
            '    move-result-object v0\n'
            '    const/16 v2, 0x63\n'
            '    invoke-interface {v0, v1, v2}, Landroid/content/SharedPreferences$Editor;->putInt(Ljava/lang/String;I)Landroid/content/SharedPreferences$Editor;\n'
            '    move-result-object v0\n'
            '    invoke-interface {v0}, Landroid/content/SharedPreferences$Editor;->apply()V\n'
            '    :cond_v6_tip'
        )
        new_tail = "\n\n".join(blocks) + "\n\n    return-void\n"
        if marker in src:
            pos = src.find(marker)
            end = src.find(".end method", pos)
            src = src[:pos] + new_tail + src[end:]
        else:
            tail = (
                "    :cond_4\n"
                "    invoke-static {}, Lcom/Fix/Pref;->getSharedPreferences()Landroid/content/SharedPreferences;\n\n"
                "    move-result-object v0\n\n"
                "    return-void\n"
                ".end method"
            )
            if tail not in src:
                raise RuntimeError("Could not locate initMenuValue tail in AGC.smali")
            src = src.replace(tail, "    :cond_4\n    " + new_tail + ".end method", 1)
        open(agc, "w", encoding="utf-8").write(src)
        print(f"  [ok] smali_classes2/com/AGC.smali: Hexagon->0 + {len(INIT_DEFAULTS)} SunCam defaults + tooltip silence")

    # 5. MediaTek MT6878 vendor session keys (TetrisMtkKeys + Lluz hook)
    tk_path = os.path.join(dec_dir, "smali_classes2", "com", "TetrisMtkKeys.smali")
    open(tk_path, "w", encoding="utf-8").write(TETRIS_MTK_KEYS_SMALI)
    print("  [ok] smali_classes2/com/TetrisMtkKeys.smali written")

    luz_path = os.path.join(dec_dir, "smali_classes2", "luz.smali")
    if os.path.exists(luz_path):
        lsrc = open(luz_path, "r", encoding="utf-8").read()
        if "TetrisMtkKeys;->apply" not in lsrc:
            a_old = "    iget-object v1, p0, Lluz;->a:Landroid/hardware/camera2/CaptureRequest$Builder;\n\n    invoke-virtual {v1}, Landroid/hardware/camera2/CaptureRequest$Builder;->build()Landroid/hardware/camera2/CaptureRequest;"
            a_new = "    iget-object v1, p0, Lluz;->a:Landroid/hardware/camera2/CaptureRequest$Builder;\n\n    invoke-static {v1}, Lcom/TetrisMtkKeys;->apply(Landroid/hardware/camera2/CaptureRequest$Builder;)V\n\n    invoke-virtual {v1}, Landroid/hardware/camera2/CaptureRequest$Builder;->build()Landroid/hardware/camera2/CaptureRequest;"
            lsrc = lsrc.replace(a_old, a_new, 1)
        if "TetrisMtkKeys;->filterValue" not in lsrc:
            b_old = "    :goto_0\n    invoke-virtual {v0, p1, p2}, Landroid/hardware/camera2/CaptureRequest$Builder;->set(Landroid/hardware/camera2/CaptureRequest$Key;Ljava/lang/Object;)V"
            b_new = "    :goto_0\n    invoke-static {p1, p2}, Lcom/TetrisMtkKeys;->filterValue(Landroid/hardware/camera2/CaptureRequest$Key;Ljava/lang/Object;)Ljava/lang/Object;\n\n    move-result-object p2\n\n    invoke-virtual {v0, p1, p2}, Landroid/hardware/camera2/CaptureRequest$Builder;->set(Landroid/hardware/camera2/CaptureRequest$Key;Ljava/lang/Object;)V"
            lsrc = lsrc.replace(b_old, b_new, 1)
        open(luz_path, "w", encoding="utf-8").write(lsrc)
        print("  [ok] smali_classes2/luz.smali: hooked TetrisMtkKeys.apply + filterValue")

    # 6. Mirror key defaults in res/xml/camera_preferences.xml
    xml_updates = {
        "pref_hexagon_key": "false",
        "pref_show_button_ois": "false",
        "pref_show_button_tf": "false",
        "pref_show_button_af": "false",
        "pref_show_button_expslide": "false",
        "pref_show_button_aperture": "false",
        "pref_show_button_upscale": "false",
        "pref_show_button_pro": "false",
        "pref_show_button_hdrnet": "false",
        "pref_show_button_pat": "false",
        "pref_raw_key_main": "2",
        "pref_raw_key_front": "2",
        "pref_camera_raw_output_option_available_key": "true",
        "pref_manual_iso_noise_key": "4480",
        "pref_manual_iso_noise_key_front": "1600",
        "pref_noise_model_key": "86",
        "pref_noise_model_key_front": "104",
        "pref_satCCT_key": "1.07",
        "pref_satCCT_R_key": "1.03",
        "pref_satCCT_G_key": "0.99",
        "pref_satCCT_B_key": "0.99",
        "pref_satCCT_key_front": "1.05",
        "pref_satCCT_R_key_front": "1.02",
        "pref_satCCT_G_key_front": "0.99",
        "pref_satCCT_B_key_front": "0.99",
        "pref_hdrregion_key": "7",
        "pref_hdrregion_key_front": "7",
        "pref_exposure_portrait_option_available_key": "0",
        "pref_zsl_frames_key": "7",
        "pref_zsl_frames_key_front": "6",
        "pref_frames_hdr_key": "12",
        "pref_frames_hdr_key_front": "10",
        "pref_model_key": "14",
        "pref_model_key_front": "14",
        "pref_awb_key": "4",
        "pref_awb_key_front": "5",
        "pref_color_transform_key": "0",
        "pref_color_transform_key_front": "0",
        "pref_hdrregion_key": "8",
        "pref_hdrregion_key_front": "8",
        "pref_qjpg_key": "99",
        "pref_focus_lock_time_key": "8",
        "pref_camera_enable_iris": "false",
        "pref_camera_dynamic_depth_enabled_key": "true",
        "pref_camera_coach_key": "false",
        "pref_vfres_key": "false",
        "pref_vffps_key": "true",
        "pref_vffps_low_key": "30",
        "pref_vffps_high_key": "30",
        "pref_vffps_key_front": "true",
        "pref_vffps_low_key_front": "30",
        "pref_vffps_high_key_front": "30",
    }
    for rel in ("res/xml/camera_preferences.xml", "res/xml/camera_material_preferences.xml"):
        p = os.path.join(dec_dir, rel)
        if not os.path.exists(p):
            continue
        txt = open(p, "r", encoding="utf-8").read()
        changed = 0
        for key, val in xml_updates.items():
            txt, n = replace_xml_default(txt, key, val)
            changed += n
        if changed:
            open(p, "w", encoding="utf-8").write(txt)
            print(f"  [ok] {rel}: {changed} defaults synced")

    # 7. Branding cleanup (remove LMC by Hasli splash, logo, credits, Dev Settings, dead AUX menu)
    cover_xml = os.path.join(dec_dir, "res", "drawable", "cover.xml")
    if os.path.exists(cover_xml):
        open(cover_xml, "w", encoding="utf-8").write(
            '<?xml version="1.0" encoding="utf-8"?>\n'
            '<layer-list xmlns:android="http://schemas.android.com/apk/res/android">\n'
            '    <item><color android:color="#ff000000" /></item>\n'
            '    <item android:gravity="center" android:height="88.0dip" android:width="88.0dip" '
            'android:drawable="@mipmap/adaptiveproduct_pixelcamera_launcher" />\n'
            '</layer-list>\n'
        )
        print("  [ok] res/drawable/cover.xml: replaced LMC splash with official Pixel Camera icon")

    sig_xml = os.path.join(dec_dir, "res", "layout", "signaturehasli.xml")
    if os.path.exists(sig_xml):
        open(sig_xml, "w", encoding="utf-8").write(
            '<?xml version="1.0" encoding="utf-8"?>\n'
            '<FrameLayout android:layout_width="0.0dip" android:layout_height="0.0dip" '
            'xmlns:android="http://schemas.android.com/apk/res/android" />\n'
        )
        print("  [ok] res/layout/signaturehasli.xml: removed byHasli logo")

    thx_xml = os.path.join(dec_dir, "res", "layout", "hsl_thx.xml")
    if os.path.exists(thx_xml):
        open(thx_xml, "w", encoding="utf-8").write(
            '<?xml version="1.0" encoding="utf-8"?>\n'
            '<LinearLayout android:orientation="vertical" android:layout_width="fill_parent" '
            'android:layout_height="wrap_content" android:padding="24.0dip" '
            'xmlns:android="http://schemas.android.com/apk/res/android">\n'
            '    <TextView android:textStyle="bold" android:textSize="20.0sp" '
            'android:layout_width="fill_parent" android:layout_height="wrap_content" '
            'android:text="SunCam" android:textAlignment="center" />\n'
            '    <TextView android:layout_width="fill_parent" android:layout_height="wrap_content" '
            'android:layout_marginTop="8.0dip" '
            'android:text="Based on Hasli GCam · by @sid_imp\nTuned for Nothing CMF Phone 1 (Tetris / MT6878)" '
            'android:textAlignment="center" />\n'
            '</LinearLayout>\n'
        )
        print("  [ok] res/layout/hsl_thx.xml: rebranded to SunCam")

    # Clean res/values/strings.xml (replace LMC/Hasli strings)
    strings_path = os.path.join(dec_dir, "res", "values", "strings.xml")
    if os.path.exists(strings_path):
        stxt = open(strings_path, "r", encoding="utf-8").read()
        str_repls = {
            "hsl_screentweak": "SunCam tweaks",
            "hsl_vibro": "Enable SunCam button vibration",
            "hsl_info_author": "SunCam · based on Hasli GCam by @sid_imp",
            "hsl_a_a": "SunCam",
            "hsl_a_b": "Based on Hasli GCam · by @sid_imp",
            "hsl_a_c": "Tuned for Nothing CMF Phone 1 (IMX882 + GC16B3C).",
            "hsl_a_d": "",
            "hsl_lmc": "About SunCam",
        }
        for k, val in str_repls.items():
            stxt = re.sub(rf'(<string name="{re.escape(k)}">)[^<]*(</string>)', rf"\g<1>{val}\g<2>", stxt)
        open(strings_path, "w", encoding="utf-8").write(stxt)
        print("  [ok] res/values/strings.xml: LMC/Hasli strings rebranded to SunCam")

    # Remove Developer Settings, About/Telegram/Mod-ad screens, byHasli footer, and dead AUX lens menu
    import xml.etree.ElementTree as ET
    ANDROID_NS = "{http://schemas.android.com/apk/res/android}"
    ET.register_namespace("android", "http://schemas.android.com/apk/res/android")

    def clean_pref_xml(xml_path, drop_keys, drop_layouts):
        if not os.path.exists(xml_path):
            return 0
        tree = ET.parse(xml_path)
        root = tree.getroot()
        removed = 0
        def recurse(parent):
            nonlocal removed
            for child in list(parent):
                k = child.get(ANDROID_NS + "key", "")
                lay = child.get(ANDROID_NS + "layout", "")
                if k in drop_keys or lay in drop_layouts:
                    parent.remove(child)
                    removed += 1
                else:
                    recurse(child)
        recurse(root)
        tree.write(xml_path, encoding="utf-8", xml_declaration=True)
        return removed

    r1 = clean_pref_xml(
        os.path.join(dec_dir, "res", "xml", "camera_preferences.xml"),
        drop_keys={
            "pref_category_developer",
            "pref_screen_aux",
            "pref_category_about2",
            "pref_category_about3",
            "pref_category_about4",
            "pref_category_about5",
            "pref_category_about6",
            "pref_category_about7",
        },
        drop_layouts={"@layout/signaturehasli"},
    )
    # Also remove the top-level "About modification" PreferenceScreen (key="screen_manual_id" with @string/hsl_lmc)
    cp_path = os.path.join(dec_dir, "res", "xml", "camera_preferences.xml")
    if os.path.exists(cp_path):
        tree = ET.parse(cp_path)
        root = tree.getroot()
        for ch in list(root):
            if ch.get(ANDROID_NS + "key") == "screen_manual_id" and ch.get(ANDROID_NS + "title") == "@string/hsl_lmc":
                root.remove(ch)
                r1 += 1
        tree.write(cp_path, encoding="utf-8", xml_declaration=True)
    r2 = clean_pref_xml(
        os.path.join(dec_dir, "res", "xml", "camera_material_preferences.xml"),
        drop_keys={"pref_category_developer", "pref_category_help_and_feedback"},
        drop_layouts=set(),
    )
    print(f"  [ok] Settings cleaned: removed {r1} entries from camera_preferences.xml, {r2} from camera_material_preferences.xml")

    # 7b. Guard djh.a(PreferenceScreen) against null so removing Developer Settings never crashes Settings
    djh_path = os.path.join(dec_dir, "smali", "djh.smali")
    if os.path.exists(djh_path):
        dsrc = open(djh_path, "r", encoding="utf-8").read()
        old_d = (
            ".method public final a(Landroid/preference/PreferenceScreen;)V\n"
            "    .locals 9\n\n"
            "    iput-object p1, p0, Ldjh;->c:Landroid/preference/PreferenceScreen;"
        )
        new_d = (
            ".method public final a(Landroid/preference/PreferenceScreen;)V\n"
            "    .locals 9\n\n"
            "    if-nez p1, :cond_sid_dev_ok\n\n"
            "    return-void\n\n"
            "    :cond_sid_dev_ok\n"
            "    iput-object p1, p0, Ldjh;->c:Landroid/preference/PreferenceScreen;"
        )
        if old_d in dsrc:
            open(djh_path, "w", encoding="utf-8").write(dsrc.replace(old_d, new_d, 1))
            print("  [ok] smali/djh.smali: null-guarded Developer Settings loader")

    # 7c. Remove remaining top Settings "lmc BY HASLI 8.4r18" header logo (res/layout/signature.xml)
    sig_top = os.path.join(dec_dir, "res", "layout", "signature.xml")
    if os.path.exists(sig_top):
        open(sig_top, "w", encoding="utf-8").write(
            '<?xml version="1.0" encoding="utf-8"?>\n'
            '<LinearLayout android:orientation="vertical" android:gravity="center" '
            'android:layout_width="fill_parent" android:layout_height="wrap_content" '
            'android:paddingTop="16.0dip" android:paddingBottom="16.0dip" '
            'xmlns:android="http://schemas.android.com/apk/res/android">\n'
            '    <TextView android:textStyle="bold" android:textSize="24.0sp" '
            'android:textColor="#ffffffff" android:layout_width="wrap_content" '
            'android:layout_height="wrap_content" android:text="SunCam" />\n'
            '    <TextView android:textSize="13.0sp" android:textColor="#ffb8b8b8" '
            'android:layout_marginTop="4.0dip" android:layout_width="wrap_content" '
            'android:layout_height="wrap_content" android:text="Based on Hasli GCam · by @sid_imp" />\n'
            '</LinearLayout>\n'
        )
        print("  [ok] res/layout/signature.xml: replaced LMC header logo with clean SunCam title")
    sig_drw = os.path.join(dec_dir, "res", "drawable", "signature.xml")
    if os.path.exists(sig_drw):
        open(sig_drw, "w", encoding="utf-8").write(
            '<?xml version="1.0" encoding="utf-8"?>\n'
            '<shape xmlns:android="http://schemas.android.com/apk/res/android">\n'
            '    <solid android:color="#00000000" />\n'
            '</shape>\n'
        )
        print("  [ok] res/drawable/signature.xml: blanked LMC vector logo")
    # Replace tiny LMC icon on "SidCam tweaks" with clean Material icon
    cp_xml = os.path.join(dec_dir, "res", "xml", "camera_preferences.xml")
    if os.path.exists(cp_xml):
        csrc = open(cp_xml, "r", encoding="utf-8").read()
        if '@drawable/hsl_tweak' in csrc:
            open(cp_xml, "w", encoding="utf-8").write(csrc.replace('@drawable/hsl_tweak', '@drawable/quantum_gm_ic_auto_awesome_gm_grey_24'))
            print("  [ok] camera_preferences.xml: replaced LMC tweak icon with Material sparkle icon")

    # 7d. Force Motion Photo (pref_micro_mode) default OFF in huv.smali (fixes viewfinder jitter regression)
    huv_path = os.path.join(dec_dir, "smali_classes2", "huv.smali")
    if os.path.exists(huv_path):
        hv = open(huv_path, "r", encoding="utf-8").read()
        old_hv = (
            '    :cond_3\n'
            '    const-string v1, "pref_micro_mode"\n\n'
            '    invoke-virtual {v0, v1, v2}, Lhtp;->b(Ljava/lang/String;I)Llda;'
        )
        new_hv = (
            '    :cond_3\n'
            '    const-string v1, "pref_micro_mode"\n\n'
            '    const/4 v2, 0x0\n\n'
            '    invoke-virtual {v0, v1, v2}, Lhtp;->b(Ljava/lang/String;I)Llda;'
        )
        if old_hv in hv:
            open(huv_path, "w", encoding="utf-8").write(hv.replace(old_hv, new_hv, 1))
            print("  [ok] smali_classes2/huv.smali: pref_micro_mode default forced OFF (smooth viewfinder)")

    # 7e. Force Video default FPS = 60 (Lhtg.d) in hhg.smali & hvb.smali
    hhg_path = os.path.join(dec_dir, "smali_classes2", "hhg.smali")
    if os.path.exists(hhg_path):
        hs = open(hhg_path, "r", encoding="utf-8").read()
        old_h = '    sget-object v4, Lhtg;->c:Lhtg;\n\n    :goto_0\n    sget-object v5, Ldcu;->v:Lddg;'
        new_h = '    sget-object v4, Lhtg;->d:Lhtg;\n\n    :goto_0\n    sget-object v5, Ldcu;->v:Lddg;'
        if old_h in hs:
            open(hhg_path, "w", encoding="utf-8").write(hs.replace(old_h, new_h, 1))
            print("  [ok] smali_classes2/hhg.smali: Video default FPS -> FPS_60 (Lhtg.d)")
    hvb_path = os.path.join(dec_dir, "smali_classes2", "hvb.smali")
    if os.path.exists(hvb_path):
        vbs = open(hvb_path, "r", encoding="utf-8").read()
        old_vb = (
            '    sget-object p2, Lhtg;->c:Lhtg;\n\n'
            '    invoke-virtual {p2}, Lhtg;->name()Ljava/lang/String;\n\n'
            '    move-result-object p2\n\n'
            '    const-string v0, "pref_video_fps_p2018_key"'
        )
        new_vb = (
            '    sget-object p2, Lhtg;->d:Lhtg;\n\n'
            '    invoke-virtual {p2}, Lhtg;->name()Ljava/lang/String;\n\n'
            '    move-result-object p2\n\n'
            '    const-string v0, "pref_video_fps_p2018_key"'
        )
        if old_vb in vbs:
            open(hvb_path, "w", encoding="utf-8").write(vbs.replace(old_vb, new_vb, 1))
            print("  [ok] smali_classes2/hvb.smali: migration Video FPS -> FPS_60 (Lhtg.d)")

    # 7f. Remove unsupported Slow Motion 1/8x (240fps) button completely in ctl.smali so ONLY hardware-supported
    #     1/4x (1080p@120fps) appears — eliminates camerahalserver SIGABRT & stuck touch permanently!
    ctl_path = os.path.join(dec_dir, "smali", "ctl.smali")
    if os.path.exists(ctl_path):
        csrc = open(ctl_path, "r", encoding="utf-8").read()
        start_m = "    sget-object v4, Ljrl;->f:Ljrl;\n\n    invoke-virtual {v1, v4}, Ljrl;->equals(Ljava/lang/Object;)Z\n\n    move-result v4\n\n    if-eqz v4, :cond_4"
        end_m = "    :cond_4\n    const/4 v7, 0x2"
        if start_m in csrc and end_m in csrc:
            p1 = csrc.index(start_m)
            p2 = csrc.index(end_m, p1)
            new_slowmo_block = (
                "    sget-object v4, Ljrl;->f:Ljrl;\n\n"
                "    invoke-virtual {v1, v4}, Ljrl;->equals(Ljava/lang/Object;)Z\n\n"
                "    move-result v4\n\n"
                "    if-eqz v4, :cond_4\n\n"
                "    iget-object v4, v3, Lctn;->a:Landroid/content/Context;\n\n"
                "    const/4 v5, 0x2\n\n"
                "    new-array v10, v5, [Ljava/lang/Object;\n\n"
                "    const/4 v5, 0x1\n\n"
                "    invoke-static {v5}, Ljava/lang/Integer;->valueOf(I)Ljava/lang/Integer;\n\n"
                "    move-result-object v8\n\n"
                "    const/4 v11, 0x0\n\n"
                "    aput-object v8, v10, v11\n\n"
                "    const/4 v11, 0x4\n\n"
                "    invoke-static {v11}, Ljava/lang/Integer;->valueOf(I)Ljava/lang/Integer;\n\n"
                "    move-result-object v11\n\n"
                "    aput-object v11, v10, v5\n\n"
                "    const v5, 0x7f140033\n\n"
                "    invoke-virtual {v4, v5, v10}, Landroid/content/Context;->getString(I[Ljava/lang/Object;)Ljava/lang/String;\n\n"
                "    move-result-object v4\n\n"
                "    const/4 v10, 0x0\n\n"
                "    invoke-static {v10}, Ljava/lang/Integer;->valueOf(I)Ljava/lang/Integer;\n\n"
                "    move-result-object v8\n\n"
                "    iget-object v5, v3, Lctn;->d:Ljava/lang/String;\n\n"
                "    invoke-virtual {v9, v8, v5}, Lols;->l(Ljava/lang/Object;Ljava/lang/Object;)V\n\n"
                "    invoke-virtual {v9, v8, v4}, Lols;->l(Ljava/lang/Object;Ljava/lang/Object;)V\n\n"
                "    iget-object v3, v3, Lctn;->a:Landroid/content/Context;\n\n"
                "    invoke-virtual {v3}, Landroid/content/Context;->getResources()Landroid/content/res/Resources;\n\n"
                "    move-result-object v3\n\n"
                "    const v4, 0x7f1404c7\n\n"
                "    invoke-virtual {v3, v4}, Landroid/content/res/Resources;->getString(I)Ljava/lang/String;\n\n"
                "    move-result-object v3\n\n"
                "    invoke-virtual {v9, v8, v3}, Lols;->l(Ljava/lang/Object;Ljava/lang/Object;)V\n\n"
                "    invoke-static {v9}, Lols;->s(Loqt;)Lols;\n\n"
                "    move-result-object v3\n\n"
                "    move-object v5, v3\n\n"
                "    const/4 v7, 0x2\n\n"
                "    goto :goto_1\n\n"
            )
            open(ctl_path, "w", encoding="utf-8").write(csrc[:p1] + new_slowmo_block + csrc[p2:])
            print("  [ok] smali/ctl.smali: Slow Motion now shows ONLY supported 1/4x (1080p@120fps); 1/8x removed")

    # 7h. Request 120 Hz display refresh rate in CameraActivity for silky tab-switch animations on ALL ROMs
    ca_path = os.path.join(dec_dir, "smali", "com", "google", "android", "apps", "camera", "legacy", "app", "activity", "main", "CameraActivity.smali")
    if os.path.exists(ca_path):
        cas = open(ca_path, "r", encoding="utf-8").read()
        if "preferredRefreshRate" not in cas:
            old_ca = (
                "    :goto_2\n"
                "    invoke-virtual {v0, v2}, Landroid/view/Window;->setAttributes(Landroid/view/WindowManager$LayoutParams;)V"
            )
            new_ca = (
                "    :goto_2\n"
                "    const/high16 v5, 0x42f00000    # 120.0f\n\n"
                "    iput v5, v2, Landroid/view/WindowManager$LayoutParams;->preferredRefreshRate:F\n\n"
                "    invoke-virtual {v0, v2}, Landroid/view/Window;->setAttributes(Landroid/view/WindowManager$LayoutParams;)V"
            )
            if old_ca in cas:
                open(ca_path, "w", encoding="utf-8").write(cas.replace(old_ca, new_ca, 1))
                print("  [ok] CameraActivity.smali: preferredRefreshRate=120.0f (smooth 120 Hz UI/tab animations)")

    # 7g. Also redirect any remaining FPS_240_HFR_8X (Lldz.h) -> FPS_120_HFR_4X (Lldz.g)
    for rel_sm in (os.path.join("smali", "fzh.smali"), os.path.join("smali", "esp.smali")):
        sp = os.path.join(dec_dir, rel_sm)
        if os.path.exists(sp):
            ssrc = open(sp, "r", encoding="utf-8").read()
            cnt = ssrc.count("Lldz;->h:Lldz;")
            if cnt:
                open(sp, "w", encoding="utf-8").write(ssrc.replace("Lldz;->h:Lldz;", "Lldz;->g:Lldz;"))
                print(f"  [ok] {rel_sm}: redirected {cnt} FPS_240_HFR_8X -> FPS_120_HFR_4X (fixes HAL crash)")

    # 7i. Force full Pixel 6 Portrait depth, RAW blur (rear+front), neural matting, Spotlight v1/v2 & Firefly relighting
    hfw_path = os.path.join(dec_dir, "smali_classes2", "hfw.smali")
    if os.path.exists(hfw_path):
        hf = open(hfw_path, "r", encoding="utf-8").read()
        hf_changed = 0
        for old_blk, new_blk in (
            (
                "    iget-boolean v1, v14, Lhfw;->p:Z\n\n    iget-wide v2, v0, Lcom/google/googlex/gcam/PortraitRequest;->a:J\n\n    invoke-static {v2, v3, v0, v1}, Lcom/google/googlex/gcam/GcamModuleJNI;->PortraitRequest_embed_gdepth_metadata_set(JLcom/google/googlex/gcam/PortraitRequest;Z)V",
                "    const/4 v1, 0x1\n\n    iget-wide v2, v0, Lcom/google/googlex/gcam/PortraitRequest;->a:J\n\n    invoke-static {v2, v3, v0, v1}, Lcom/google/googlex/gcam/GcamModuleJNI;->PortraitRequest_embed_gdepth_metadata_set(JLcom/google/googlex/gcam/PortraitRequest;Z)V",
            ),
            (
                "    iget-object v1, v14, Lhfw;->f:Lddf;\n\n    sget-object v2, Lddx;->z:Lddg;\n\n    invoke-interface {v1, v2}, Lddf;->k(Lddg;)Z\n\n    move-result v1\n\n    iget-wide v2, v0, Lcom/google/googlex/gcam/PortraitRequest;->a:J\n\n    invoke-static {v2, v3, v0, v1}, Lcom/google/googlex/gcam/GcamModuleJNI;->PortraitRequest_allow_raw_blur_rear_set(JLcom/google/googlex/gcam/PortraitRequest;Z)V",
                "    const/4 v1, 0x1\n\n    iget-wide v2, v0, Lcom/google/googlex/gcam/PortraitRequest;->a:J\n\n    invoke-static {v2, v3, v0, v1}, Lcom/google/googlex/gcam/GcamModuleJNI;->PortraitRequest_allow_raw_blur_rear_set(JLcom/google/googlex/gcam/PortraitRequest;Z)V",
            ),
            (
                "    iget-object v1, v14, Lhfw;->f:Lddf;\n\n    sget-object v2, Lddx;->y:Lddg;\n\n    invoke-interface {v1, v2}, Lddf;->k(Lddg;)Z\n\n    move-result v1\n\n    iget-wide v2, v0, Lcom/google/googlex/gcam/PortraitRequest;->a:J\n\n    invoke-static {v2, v3, v0, v1}, Lcom/google/googlex/gcam/GcamModuleJNI;->PortraitRequest_allow_raw_blur_front_set(JLcom/google/googlex/gcam/PortraitRequest;Z)V",
                "    const/4 v1, 0x1\n\n    iget-wide v2, v0, Lcom/google/googlex/gcam/PortraitRequest;->a:J\n\n    invoke-static {v2, v3, v0, v1}, Lcom/google/googlex/gcam/GcamModuleJNI;->PortraitRequest_allow_raw_blur_front_set(JLcom/google/googlex/gcam/PortraitRequest;Z)V",
            ),
            (
                "    iget-object v1, v14, Lhfw;->f:Lddf;\n\n    sget-object v2, Lddx;->B:Lddg;\n\n    invoke-interface {v1, v2}, Lddf;->k(Lddg;)Z\n\n    move-result v1\n\n    const/4 v2, 0x1\n\n    if-eqz v1, :cond_2\n\n    const/4 v1, 0x3\n\n    invoke-static {v1}, Lfcy;->v(I)I\n\n    move-result v1\n\n    goto :goto_0\n\n    :cond_2\n    invoke-static {v2}, Lfcy;->v(I)I\n\n    move-result v1\n\n    :goto_0\n    iget-wide v3, v0, Lcom/google/googlex/gcam/PortraitRequest;->a:J\n\n    invoke-static {v3, v4, v0, v1}, Lcom/google/googlex/gcam/GcamModuleJNI;->PortraitRequest_relighting_option_set(JLcom/google/googlex/gcam/PortraitRequest;I)V",
                "    const/4 v2, 0x1\n\n    const/4 v1, 0x3\n\n    invoke-static {v1}, Lfcy;->v(I)I\n\n    move-result v1\n\n    iget-wide v3, v0, Lcom/google/googlex/gcam/PortraitRequest;->a:J\n\n    invoke-static {v3, v4, v0, v1}, Lcom/google/googlex/gcam/GcamModuleJNI;->PortraitRequest_relighting_option_set(JLcom/google/googlex/gcam/PortraitRequest;I)V",
            ),
            (
                "    iget-object v1, v14, Lhfw;->f:Lddf;\n\n    sget-object v3, Lddx;->D:Lddg;\n\n    invoke-interface {v1, v3}, Lddf;->k(Lddg;)Z\n\n    move-result v1\n\n    iget-wide v3, v0, Lcom/google/googlex/gcam/PortraitRequest;->a:J\n\n    invoke-static {v3, v4, v0, v1}, Lcom/google/googlex/gcam/GcamModuleJNI;->PortraitRequest_use_spotlight_enhance_set(JLcom/google/googlex/gcam/PortraitRequest;Z)V",
                "    const/4 v1, 0x1\n\n    iget-wide v3, v0, Lcom/google/googlex/gcam/PortraitRequest;->a:J\n\n    invoke-static {v3, v4, v0, v1}, Lcom/google/googlex/gcam/GcamModuleJNI;->PortraitRequest_use_spotlight_enhance_set(JLcom/google/googlex/gcam/PortraitRequest;Z)V",
            ),
            (
                "    iget-object v1, v14, Lhfw;->f:Lddf;\n\n    sget-object v3, Lddx;->E:Lddg;\n\n    invoke-interface {v1, v3}, Lddf;->k(Lddg;)Z\n\n    move-result v1\n\n    iget-wide v3, v0, Lcom/google/googlex/gcam/PortraitRequest;->a:J\n\n    invoke-static {v3, v4, v0, v1}, Lcom/google/googlex/gcam/GcamModuleJNI;->PortraitRequest_use_spotlight_enhance_v2_set(JLcom/google/googlex/gcam/PortraitRequest;Z)V",
                "    const/4 v1, 0x1\n\n    iget-wide v3, v0, Lcom/google/googlex/gcam/PortraitRequest;->a:J\n\n    invoke-static {v3, v4, v0, v1}, Lcom/google/googlex/gcam/GcamModuleJNI;->PortraitRequest_use_spotlight_enhance_v2_set(JLcom/google/googlex/gcam/PortraitRequest;Z)V",
            ),
            (
                "    iget-object v1, v14, Lhfw;->f:Lddf;\n\n    sget-object v3, Lddx;->s:Lddg;\n\n    invoke-interface {v1, v3}, Lddf;->k(Lddg;)Z\n\n    move-result v1\n\n    iget-wide v3, v0, Lcom/google/googlex/gcam/PortraitRequest;->a:J\n\n    invoke-static {v3, v4, v0, v1}, Lcom/google/googlex/gcam/GcamModuleJNI;->PortraitRequest_apply_portrait_matting_set(JLcom/google/googlex/gcam/PortraitRequest;Z)V",
                "    const/4 v1, 0x1\n\n    iget-wide v3, v0, Lcom/google/googlex/gcam/PortraitRequest;->a:J\n\n    invoke-static {v3, v4, v0, v1}, Lcom/google/googlex/gcam/GcamModuleJNI;->PortraitRequest_apply_portrait_matting_set(JLcom/google/googlex/gcam/PortraitRequest;Z)V",
            ),
        ):
            if old_blk in hf:
                hf = hf.replace(old_blk, new_blk, 1)
                hf_changed += 1
        if hf_changed:
            open(hfw_path, "w", encoding="utf-8").write(hf)
            print(f"  [ok] smali_classes2/hfw.smali: forced {hf_changed} Pixel Portrait depth/blur/matting/relight flags ON")

    # 7j. Natural / Leica viewfinder toggle mirrored to Auto Night Sight (bottom-left of zoomSlider)
    act_main = os.path.join(dec_dir, "res", "layout", "activity_main.xml")
    if os.path.exists(act_main):
        am = open(act_main, "r", encoding="utf-8").read()
        old_box = 'custom:gca_box="modeSlider">\n        <FrameLayout android:layout_gravity="bottom|center|left"'
        new_box = 'custom:gca_box="zoomSlider">\n        <FrameLayout android:layout_gravity="bottom|center|left"'
        if old_box in am:
            open(act_main, "w", encoding="utf-8").write(am.replace(old_box, new_box, 1))
            print("  [ok] activity_main.xml: moved Natural/Leica toggle pill to zoomSlider (exact mirror of Auto Night Sight)")
        elif "MC.UI.Button.Leica" not in am:
            help_anchor = '<ViewStub android:id="@id/help_ui" android:layout="@layout/toggle_layout" android:layout_width="fill_parent" android:layout_height="fill_parent" android:layout_alignParentBottom="true" custom:gca_box="modeSlider" />'
            leica_toggle = (
                help_anchor + '\n'
                '    <FrameLayout android:clipChildren="false" android:clipToPadding="false" '
                'android:layout_width="fill_parent" android:layout_height="fill_parent" '
                'android:layout_alignParentBottom="true" custom:gca_box="zoomSlider">\n'
                '        <FrameLayout android:layout_gravity="bottom|center|left" '
                'android:clipChildren="false" android:clipToPadding="false" '
                'android:layout_width="wrap_content" android:layout_height="@dimen/toggle_ui_height" '
                'android:layout_marginStart="@dimen/toggle_ui_margin" android:layout_marginEnd="@dimen/toggle_ui_margin">\n'
                '            <MC.UI.Button.Leica android:layout_gravity="center" '
                'android:layout_width="@dimen/toggle_button_width" android:layout_height="@dimen/toggle_button_height" '
                'android:layout_marginTop="4.0dip" android:textOn="" android:textOff="" '
                'android:stateListAnimator="@null" android:contentDescription="Look: Natural" />\n'
                '        </FrameLayout>\n'
                '    </FrameLayout>'
            )
            if help_anchor in am:
                open(act_main, "w", encoding="utf-8").write(am.replace(help_anchor, leica_toggle, 1))
                print("  [ok] activity_main.xml: added Natural/Leica toggle pill (bottom-left mirror of Auto Night Sight)")

    # Refine leica_off.xml / leica_on.xml: exact 32dp visible circle (matches Auto Night Sight 84x84px)
    # inside a generous 48dp touch target using viewport 37.5 + translate(6.25, 6.25)
    for fn, is_off in (("leica_off.xml", True), ("leica_on.xml", False)):
        lp = os.path.join(dec_dir, "res", "drawable", fn)
        if os.path.exists(lp):
            lx = open(lp, "r", encoding="utf-8").read()
            if is_off:
                lx = lx.replace('android:fillColor="#d91b1b1e"', 'android:fillColor="#cc202124"', 1)
                lx = lx.replace('android:fillColor="#d91b1b1e"', 'android:fillColor="#66ffffff"', 1)
            if 'android:viewportWidth="37.5"' not in lx:
                lx = lx.replace(
                    'android:height="25.0dip" android:width="25.0dip" android:viewportWidth="25.0" android:viewportHeight="25.0"',
                    'android:height="48.0dip" android:width="48.0dip" android:viewportWidth="37.5" android:viewportHeight="37.5"',
                )
                lx = re.sub(
                    r'(xmlns:android="http://schemas.android.com/apk/res/android">)\s*',
                    r'\1\n    <group android:translateX="6.25" android:translateY="6.25">\n    ',
                    lx,
                    count=1,
                )
                lx = lx.replace("</vector>", "    </group>\n</vector>", 1)
            open(lp, "w", encoding="utf-8").write(lx)
            print(f"  [ok] res/drawable/{fn}: scaled to exact 32dp circle inside 48dp tap target")

    # 7k. Never call System.exit(0) / GetRestartMethodFront() on front/rear lens switch!
    csb_lam = os.path.join(
        dec_dir, "smali", "com", "google", "android", "apps", "camera",
        "bottombar", "CameraSwitchButton$$ExternalSyntheticLambda0.smali",
    )
    if os.path.exists(csb_lam):
        cs = open(csb_lam, "r", encoding="utf-8").read()
        old_sw = '    invoke-static {}, Lcom/Helper;->GetRestartMethodFront()V'
        new_sw = (
            '    iget-object v0, p0, Lcom/google/android/apps/camera/bottombar/CameraSwitchButton$$ExternalSyntheticLambda0;->f$0:Lcom/google/android/apps/camera/bottombar/CameraSwitchButton;\n\n'
            '    invoke-virtual {v0, p1}, Lcom/google/android/apps/camera/bottombar/CameraSwitchButton;->lambda$initialize$0$com-google-android-apps-camera-bottombar-CameraSwitchButton(Landroid/view/View;)V'
        )
        if old_sw in cs:
            open(csb_lam, "w", encoding="utf-8").write(cs.replace(old_sw, new_sw, 1))
            print("  [ok] CameraSwitchButton$$ExternalSyntheticLambda0.smali: removed System.exit(0) restart on lens switch")

    # Fix LMC/UI/Button/Leica.smali (EXP->Leica bug + dynamic contentDescription)
    leica_sm = os.path.join(dec_dir, "smali_classes4", "MC", "UI", "Button", "Leica.smali")
    if os.path.exists(leica_sm):
        ls = open(leica_sm, "r", encoding="utf-8").read()
        ls = ls.replace("LMC/UI/Button/EXP;->setText", "LMC/UI/Button/Leica;->setText")
        old_off = 'invoke-virtual {p0, v0}, LMC/UI/Button/Leica;->setBackgroundResource(I)V'
        new_off = (
            'invoke-virtual {p0, v0}, LMC/UI/Button/Leica;->setBackgroundResource(I)V\n\n'
            '    const-string v3, "Look: Natural"\n\n'
            '    invoke-virtual {p0, v3}, LMC/UI/Button/Leica;->setContentDescription(Ljava/lang/CharSequence;)V'
        )
        old_on = 'invoke-virtual {p0, v1}, LMC/UI/Button/Leica;->setBackgroundResource(I)V'
        new_on = (
            'invoke-virtual {p0, v1}, LMC/UI/Button/Leica;->setBackgroundResource(I)V\n\n'
            '    const-string v3, "Look: Leica"\n\n'
            '    invoke-virtual {p0, v3}, LMC/UI/Button/Leica;->setContentDescription(Ljava/lang/CharSequence;)V'
        )
        if 'const-string v3, "Look: Natural"' not in ls and old_off in ls:
            ls = ls.replace(old_off, new_off, 1)
        if 'const-string v3, "Look: Leica"' not in ls and old_on in ls:
            ls = ls.replace(old_on, new_on, 1)
        open(leica_sm, "w", encoding="utf-8").write(ls)
        print("  [ok] smali_classes4/MC/UI/Button/Leica.smali: fixed EXP->Leica + Look contentDescription")

    # Upgrade LMC/UI/Button/Leica$1.smali: synchronous commit() + Toast feedback + ReInit()
    leica1_sm = os.path.join(dec_dir, "smali_classes4", "MC", "UI", "Button", "Leica$1.smali")
    if os.path.exists(leica1_sm):
        new_leica1 = """.class LMC/UI/Button/Leica$1;
.super Ljava/lang/Object;

# interfaces
.implements Landroid/widget/CompoundButton$OnCheckedChangeListener;


# annotations
.annotation system Ldalvik/annotation/EnclosingClass;
    value = LMC/UI/Button/Leica;
.end annotation

.annotation system Ldalvik/annotation/InnerClass;
    accessFlags = 0x0
    name = null
.end annotation


# instance fields
.field final synthetic this$0:LMC/UI/Button/Leica;


# direct methods
.method constructor <init>(LMC/UI/Button/Leica;)V
    .locals 0

    iput-object p1, p0, LMC/UI/Button/Leica$1;->this$0:LMC/UI/Button/Leica;

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method


# virtual methods
.method public onCheckedChanged(Landroid/widget/CompoundButton;Z)V
    .locals 6

    invoke-virtual {p1}, Landroid/widget/CompoundButton;->getContext()Landroid/content/Context;

    move-result-object v0

    sget v1, LMC/UI/Button/Leica;->SelState:I

    add-int/lit8 v1, v1, 0x1

    rem-int/lit8 v1, v1, 0x2

    sput v1, LMC/UI/Button/Leica;->SelState:I

    invoke-static {v0}, Landroid/preference/PreferenceManager;->getDefaultSharedPreferences(Landroid/content/Context;)Landroid/content/SharedPreferences;

    move-result-object v2

    invoke-interface {v2}, Landroid/content/SharedPreferences;->edit()Landroid/content/SharedPreferences$Editor;

    move-result-object v2

    const-string v3, "pref_shading_mode_key"

    invoke-static {v1}, Ljava/lang/String;->valueOf(I)Ljava/lang/String;

    move-result-object v4

    invoke-interface {v2, v3, v4}, Landroid/content/SharedPreferences$Editor;->putString(Ljava/lang/String;Ljava/lang/String;)Landroid/content/SharedPreferences$Editor;

    move-result-object v2

    invoke-interface {v2}, Landroid/content/SharedPreferences$Editor;->commit()Z

    invoke-static {v0}, LMC/hslh;->HapticFeedback(Landroid/content/Context;)V

    iget-object v3, p0, LMC/UI/Button/Leica$1;->this$0:LMC/UI/Button/Leica;

    invoke-virtual {v3, v0}, LMC/UI/Button/Leica;->UpdateUi(Landroid/content/Context;)V

    if-nez v1, :cond_leica_on

    const-string v4, "Look: Natural"

    goto :goto_leica_toast

    :cond_leica_on
    const-string v4, "Look: Leica"

    :goto_leica_toast
    const/4 v5, 0x0

    invoke-static {v0, v4, v5}, Landroid/widget/Toast;->makeText(Landroid/content/Context;Ljava/lang/CharSequence;I)Landroid/widget/Toast;

    move-result-object v4

    invoke-virtual {v4}, Landroid/widget/Toast;->show()V

    return-void
.end method
"""
        open(leica1_sm, "w", encoding="utf-8").write(new_leica1)
        print("  [ok] smali_classes4/MC/UI/Button/Leica$1.smali: sync commit() + Toast feedback (NO ReInit restart!)")

    # 8. Optional minification: strip unused assets, relighting nets, dead JNI, Hexagon stub, licenses & LMC drawables
    if slim:
        # KEEP Portrait 3D relighting, normals, face_light, face_model_468 & facedetector-front
        # so SunCam gets full Pixel 6 3D depth separation & portrait light!
        # Neutralize dead VideoProcessorUtils loadLibrary (companion to stripped Speech Enhancer avenh)
        vpu_path = os.path.join(dec_dir, "smali", "com", "google", "babelfish", "device", "avenh", "l2l", "apps", "common", "VideoProcessorUtils.smali")
        if os.path.exists(vpu_path):
            vsrc = open(vpu_path, "r", encoding="utf-8").read()
            vsrc = vsrc.replace('invoke-static {v0}, Ljava/lang/System;->loadLibrary(Ljava/lang/String;)V', 'nop')
            open(vpu_path, "w", encoding="utf-8").write(vsrc)
            print("  [slim] neutralized VideoProcessorUtils.loadLibrary")

        removed_bytes = 0
        strip_targets = [
            os.path.join("assets", "avenh_camera"),
            os.path.join("lib", "arm64-v8a", "libspeechenhancer_jni_avenhrealtimenative.so"),
            os.path.join("lib", "arm64-v8a", "libl2l_video_processor_utils_jni.so"),
            # KEEP all 5 Pixel Portrait/3D-Normals/Face-Mesh/Relight nets for SunCam!
            # 11 unreferenced obfuscated blobs (0 smali refs, 0 libgcastartup.so refs)
            os.path.join("assets", "54Whr4aiTT8LtOzV"),
            os.path.join("assets", "59gS5WGD4s2LscwZ"),
            os.path.join("assets", "5CmzaQERfEwKQh69"),
            os.path.join("assets", "CuETHDJLOErSjhBu"),
            os.path.join("assets", "IrODaT34Ga6oazLf"),
            os.path.join("assets", "NbIzbalccwObcaRI"),
            os.path.join("assets", "PIWmDNZBTQ2dmsmp"),
            os.path.join("assets", "dOVXlY2HN4fbXBkB"),
            os.path.join("assets", "vjsFs6WRZUXPyg7y"),
            os.path.join("assets", "xjyHsKZIiw0SRwxu"),
            os.path.join("assets", "zRSIwYf85TI7u1rm"),
            # Unused LMC/Hasli branding drawables are replaced with tiny transparent placeholders below
            # so aapt2 resource IDs in public.xml stay 100% intact.
        ]
        for rel in strip_targets:
            target = os.path.join(dec_dir, rel)
            if os.path.isdir(target):
                for root, _, files in os.walk(target):
                    for fn in files:
                        removed_bytes += os.path.getsize(os.path.join(root, fn))
                shutil.rmtree(target)
                print(f"  [slim] removed {rel}")
            elif os.path.isfile(target):
                removed_bytes += os.path.getsize(target)
                os.remove(target)
                print(f"  [slim] removed {rel}")

        # Replace LMC/Hasli branding drawables with valid 1x1 transparent PNG / empty XML (keeps public.xml IDs safe)
        import struct, zlib
        def _png_chunk(tag: bytes, data: bytes) -> bytes:
            return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        TRANSP_1X1_PNG = (
            b"\x89PNG\r\n\x1a\n"
            + _png_chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 6, 0, 0, 0))
            + _png_chunk(b"IDAT", zlib.compress(b"\x00\x00\x00\x00\x00", 9))
            + _png_chunk(b"IEND", b"")
        )
        EMPTY_SHAPE_XML = (
            '<?xml version="1.0" encoding="utf-8"?>\n'
            '<shape xmlns:android="http://schemas.android.com/apk/res/android">\n'
            '    <solid android:color="#00000000" />\n'
            '</shape>\n'
        )
        for rel in (
            os.path.join("res", "drawable-xxhdpi", "byHasli.png"),
            os.path.join("res", "drawable-xxhdpi", "hsl_lmc.png"),
        ):
            p = os.path.join(dec_dir, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "wb").write(TRANSP_1X1_PNG)
            print(f"  [slim] blanked {rel} (1x1 transparent PNG)")
        for rel in (
            os.path.join("res", "drawable", "coverhasli.xml"),
            os.path.join("res", "drawable", "lmc54px.xml"),
        ):
            p = os.path.join(dec_dir, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "w", encoding="utf-8").write(EMPTY_SHAPE_XML)
            print(f"  [slim] blanked {rel} (transparent shape)")

        # Truncate large unused res/raw files in place so aapt2 resource IDs stay intact
        for rel in (
            os.path.join("res", "raw", "third_party_licenses"),
            os.path.join("res", "raw", "libhalide_hexagon_remote_skel_signed_by_testsig.so"),
        ):
            target = os.path.join(dec_dir, rel)
            if os.path.isfile(target):
                sz = os.path.getsize(target)
                if sz > 0:
                    removed_bytes += sz
                    open(target, "wb").close()
                    print(f"  [slim] zeroed {rel} ({sz / 1e3:.1f} KB)")

        print(f"  [slim] total uncompressed stripped: {removed_bytes / 1e6:.2f} MB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True, help="Path to LMC8.4_R18F1.apk")
    ap.add_argument("--output", required=True, help="Path to output patched APK")
    ap.add_argument("--apktool", default="tools/apktool.jar")
    ap.add_argument("--signer", default="tools/uber-apk-signer.jar")
    ap.add_argument("--work", default="work/lmc_dec")
    ap.add_argument("--icon-dir", default="assets/icon", help="Dir containing mipmap* adaptiveproduct_pixelcamera* icons")
    ap.add_argument("--no-slim", action="store_true")
    ap.add_argument("--skip-decode", action="store_true")
    ap.add_argument("--keystore", default="")
    ap.add_argument("--ks-alias", default="")
    ap.add_argument("--ks-pass", default="")
    ap.add_argument("--ks-key-pass", default="")
    args = ap.parse_args()

    out_abs = os.path.abspath(args.output)
    os.makedirs(os.path.dirname(out_abs), exist_ok=True)
    work_abs = os.path.abspath(args.work)

    if not args.skip_decode:
        if os.path.exists(work_abs):
            shutil.rmtree(work_abs)
        subprocess.check_call(["java", "-Xmx4g", "-jar", args.apktool, "d", "-f", "-o", work_abs, args.input])

    apply_patches(work_abs, slim=not args.no_slim, icon_dir=args.icon_dir)

    unsigned_apk = out_abs + ".unsigned.apk"
    if os.path.exists(unsigned_apk):
        os.remove(unsigned_apk)
    subprocess.check_call(["java", "-Xmx4g", "-jar", args.apktool, "b", "-o", unsigned_apk, work_abs])

    sign_dir = os.path.dirname(out_abs)
    sign_cmd = ["java", "-jar", args.signer, "-a", unsigned_apk, "-o", sign_dir]
    if args.keystore:
        sign_cmd += ["--ks", args.keystore, "--ksAlias", args.ks_alias,
                     "--ksPass", args.ks_pass, "--ksKeyPass", args.ks_key_pass]
    subprocess.check_call(sign_cmd)

    base_no_ext = os.path.splitext(os.path.basename(unsigned_apk))[0]
    for cand in (
        os.path.join(sign_dir, f"{base_no_ext}-aligned-debugSigned.apk"),
        os.path.join(sign_dir, f"{base_no_ext}-aligned-signed.apk"),
    ):
        if os.path.exists(cand):
            if os.path.exists(out_abs):
                os.remove(out_abs)
            shutil.move(cand, out_abs)
            idsig = cand + ".idsig"
            if os.path.exists(idsig):
                os.remove(idsig)
            break
    if os.path.exists(unsigned_apk):
        os.remove(unsigned_apk)

    sz = os.path.getsize(out_abs)
    print(f"\n[DONE] {out_abs} ({sz / 1e6:.2f} MB / {sz / (1024*1024):.2f} MiB)")


if __name__ == "__main__":
    main()
