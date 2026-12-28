#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils python3
#
# SPDX-FileCopyrightText: 2024 The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#

from extract_utils.fixups_blob import (
    blob_fixup,
    blob_fixups_user_type,
)
from extract_utils.fixups_lib import (
    lib_fixups,
    lib_fixups_user_type,
)
from extract_utils.main import (
    ExtractUtils,
    ExtractUtilsModule,
)

_displayservice_ping = (
    b'_ZN7lineage10frameworks14displayservice4V1_014IEventCallback4pingEv'
)
_displayservice_unresolved = (
    rb'_ZN7lineage10frameworks14displayservice4V1_01[45]I[A-Za-z0-9_]*'
    rb'(?:linkToDeath|unlinkToDeath|getDebugInfo|getHashChain|'
    rb'interfaceChain|interfaceDescriptor|5debug|registerForNotifications)'
    rb'[A-Za-z0-9_]*'
)
_displayservice_ctor_vtable = (
    rb'_ZTCN[A-Za-z0-9_]+E\d+_'
    rb'N7lineage10frameworks14displayservice4V1_01[45]I[A-Za-z0-9_]*E'
)

# libwa_widelens_undistort.so is OpenCV-based and builds OpenCV's imgproc remap
# kernels at runtime with "-cl-fast-relaxed-math".  The Mali r54p1 userspace we
# ship hangs forever inside clBuildProgram() for
# remap_bilinear_src_u8_map_f32_y_uv_quality_high_with_centor_protect when that
# alias is used, which wedges the camera HAL's P2 streaming thread on every
# ultrawide (0.6x in MIUI camera) session.  -cl-mad-enable alone compiles fine
# and is part of what the alias implies, so swap the 23 byte literal in place.
_ldc_fast_math_opt = b' -cl-fast-relaxed-math '
_ldc_safe_math_opt = b' -cl-mad-enable        '


def _ldc_drop_fast_relaxed_math_impl(
    ctx, file, file_path, *args, tmp_dir=None, **kwargs
):
    with open(file_path, 'rb') as f:
        data = f.read()

    assert len(_ldc_fast_math_opt) == len(_ldc_safe_math_opt)
    count = data.count(_ldc_fast_math_opt)
    if count != 1:
        raise ValueError(
            f'{file_path}: expected exactly one {_ldc_fast_math_opt!r}, found {count}'
        )

    with open(file_path, 'wb') as f:
        f.write(data.replace(_ldc_fast_math_opt, _ldc_safe_math_opt))


namespace_imports = [
    'hardware/mediatek',
    'hardware/mediatek/libion_mtk',
    'hardware/xiaomi',
    'vendor/xiaomi/mt6895-common',
    'vendor/xiaomi/libmali-r54',
    'vendor/xiaomi/xaga-vndk202504',
]

lib_fixups: lib_fixups_user_type = {
    **lib_fixups,
}

blob_fixups: blob_fixups_user_type = {
    'vendor/bin/mi_thermald': blob_fixup()
        .binary_regex_replace(b'%d/on', b'%d/..'),
    # The new libhfmanager (from the connectivity stack) renamed
    # HfManager::requestCustomCmd() to HfManager::customCmd().  Patch the old
    # camera sensorprovider blob to call the new symbol (keeping the dynstr
    # slot length unchanged).
    'vendor/lib64/mt6895/libcam.utils.sensorprovider.so': blob_fixup()
        .binary_regex_replace(
            b'_ZN9HfManager16requestCustomCmdEiP10custom_cmd',
            lambda m: b'_ZN9HfManager9customCmdEiP10custom_cmd'.ljust(len(m.group(0)), b'\x00')),
    'vendor/etc/libnfc-nci.conf': blob_fixup()
        .regex_replace('NFC_DEBUG_ENABLED=1', 'NFC_DEBUG_ENABLED=0'),
    'vendor/etc/libnfc-nxp.conf': blob_fixup()
        .regex_replace('(NXPLOG_.*_LOGLEVEL)=0x03', '\\1=0x02')
        .regex_replace('NFC_DEBUG_ENABLED=1', 'NFC_DEBUG_ENABLED=0'),
    'vendor/lib64/hw/audio.primary.mediatek.so': blob_fixup()
        .replace_needed('libstagefright_foundation.so', 'libstagefright_foundation-v33.so')
        .replace_needed('libalsautils.so', 'libalsautils-v31.so')
        .replace_needed('libtinyxml2.so', 'libtinyxml2-v34.so')
        .binary_regex_replace(b'A2dpsuspendonly', b'A2dpSuspended\x00\x00')
        .binary_regex_replace(b'BTAudiosuspend', b'A2dpSuspended\x00'),
    'vendor/lib64/mt6895/libmtkcam_hal_android_app_cbadaptor.so': blob_fixup()
        .replace_needed('android.frameworks.displayservice@1.0.so',
                        'lineage.frameworks.displayservice@1.0.so')
        .binary_regex_replace(
            b'7android10frameworks14displayservice',
            b'7lineage10frameworks14displayservice')
        .binary_regex_replace(
            _displayservice_unresolved,
            lambda m: _displayservice_ping.ljust(len(m.group(0)), b'\x00'))
        .binary_regex_replace(
            _displayservice_ctor_vtable,
            lambda m: _displayservice_ping.ljust(len(m.group(0)), b'\x00')),
    ('vendor/lib64/mt6895/libmtkcam_stdutils.so', 'vendor/lib64/hw/mt6895/android.hardware.camera.provider@2.6-impl-mediatek.so'): blob_fixup()
        .replace_needed('libutils.so', 'libutils-v32.so'),
    ('vendor/lib64/mt6895/libcam.hal3a.so', 'vendor/lib64/mt6895/libcam.hal3a.ctrl.so', 'vendor/lib64/mt6895/libmtkcam_request_requlator.so'): blob_fixup()
        .add_needed('libprocessgroup_shim.so'),
    'vendor/lib64/libwa_widelens_undistort.so': blob_fixup()
        .call(_ldc_drop_fast_relaxed_math_impl),
    'vendor/lib64/libalhLDC.so': blob_fixup()
        .clear_symbol_version('AHardwareBuffer_allocate')
        .clear_symbol_version('AHardwareBuffer_describe')
        .clear_symbol_version('AHardwareBuffer_lock')
        .clear_symbol_version('AHardwareBuffer_release')
        .clear_symbol_version('AHardwareBuffer_unlock'),
    ('vendor/lib64/lib3a.ae.pipe.so', 'vendor/lib64/mt6895/libaaa_toneutil.so', 'vendor/lib64/mt6895/lib3a.flash.so', 'vendor/lib64/mt6895/lib3a.sensors.color.so', 'vendor/lib64/mt6895/lib3a.sensors.flicker.so'): blob_fixup()
        .add_needed('liblog.so')
}  # fmt: skip

module = ExtractUtilsModule(
    'xaga',
    'xiaomi',
    blob_fixups=blob_fixups,
    lib_fixups=lib_fixups,
    namespace_imports=namespace_imports,
    add_firmware_proprietary_file=True,
)

if __name__ == '__main__':
    utils = ExtractUtils.device_with_common(
        module, 'mt6895-common', module.vendor
    )
    utils.run()
