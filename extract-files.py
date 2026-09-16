#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils python3
#
# SPDX-FileCopyrightText: 2024 The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#

from extract_utils.file import File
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

namespace_imports = [
    'hardware/qcom-caf/sm8150',
    'device/sony/sm8150-common',
    'hardware/qcom-caf/wlan',
    'hardware/sony',
    'vendor/qcom/opensource/commonsys/display',
    'vendor/qcom/opensource/commonsys-intf/display',
    'vendor/qcom/opensource/dataservices',
    'vendor/qcom/opensource/display',
]

def lib_fixup_vendor_suffix(lib: str, partition: str, *args, **kwargs):
    return f'{lib}_{partition}' if partition == 'vendor' else None

libs_add_vendor_suffix = (
    'vendor.somc.hardware.miscta@1.0',
    'com.qualcomm.qti.dpm.api@1.0',
    'libmmosal',
    'vendor.qti.hardware.tui_comm@1.0',
    'vendor.qti.hardware.wifidisplaysession@1.0',
    'com.qualcomm.qti.imscmservice@1.0',
    'com.qualcomm.qti.imscmservice@2.0',
    'com.qualcomm.qti.imscmservice@2.1',
    'com.qualcomm.qti.imscmservice@2.2',
    'com.qualcomm.qti.uceservice@2.0',
    'com.qualcomm.qti.uceservice@2.1',
    'com.qualcomm.qti.uceservice@2.2',
    'vendor.qti.hardware.data.cne.internal.api@1.0',
    'vendor.qti.hardware.data.cne.internal.constants@1.0',
    'vendor.qti.hardware.data.cne.internal.server@1.0',
    'vendor.qti.hardware.data.connection@1.0',
    'vendor.qti.hardware.data.connection@1.1',
    'vendor.qti.hardware.data.dynamicdds@1.0',
    'vendor.qti.hardware.data.iwlan@1.0',
    'vendor.qti.hardware.data.qmi@1.0',
    'vendor.qti.hardware.qseecom@1.0',
    'vendor.qti.ims.callinfo@1.0',
    'vendor.qti.ims.rcsconfig@1.0',
    'vendor.qti.ims.rcsconfig@1.1',
    'vendor.qti.imsrtpservice@3.0',
    'vendor.display.color@1.0',
)

blob_fixups: blob_fixups_user_type = {
        'system/framework/WfdCommon.jar': blob_fixup()
            .apktool_patch('blob-patches/WfdCommon.patch'),
        'system_ext/lib64/libwfdservice.so': blob_fixup()
            .replace_needed('android.media.audio.common.types-V4-cpp.so', 'android.media.audio.common.types-V5-cpp.so'),
        (
            'vendor/lib64/libvpplibrary.so',
            'vendor/lib64/libswiqisettinghelper.so',
            'vendor/lib64/vendor.somc.hardware.swiqi@1.0-impl.so',
        ): blob_fixup()
            .replace_needed('android.hidl.base@1.0.so', 'libhidlbase.so'),
        'product/lib64/libdpmframework.so': blob_fixup()
            .replace_needed('libhidltransport.so', 'libcutils-v29.so'),
        'system_ext/lib64/lib-imsvideocodec.so': blob_fixup()
            .add_needed('libandroid.so')
            .add_needed('lib-imsvtshim.so'),
        (
            'vendor/lib/vendor.semc.hardware.extlight-V1-ndk_platform.so',
            'vendor/lib64/vendor.semc.hardware.extlight-V1-ndk_platform.so',
            'vendor/bin/hw/vendor.semc.hardware.extlight-service.somc',
        ): blob_fixup()
            .replace_needed('android.hardware.light-V1-ndk_platform.so', 'android.hardware.light-V1-ndk.so'),
        (
            'system/bin/cacaoserver',
            'system/lib/libcacao_client.so',
            'system/lib/libcacao_process_ctrl_gateway.so',
            'system/lib/libcacao_service.so',
            'system/lib64/libcacao_client.so',
            'system/lib64/libcacao_process_ctrl_gateway.so',
            'system/lib64/libcacao_service.so',
            'system/lib/vendor.somc.hardware.camera.cacao@1.0.so',
            'system/lib64/vendor.somc.hardware.camera.cacao@1.0.so',
            'system/lib/vendor.somc.hardware.camera.cacao@2.0.so',
            'system/lib64/vendor.somc.hardware.camera.cacao@2.0.so',
            'system/lib/vendor.somc.hardware.camera.cacao@3.0.so',
            'system/lib64/vendor.somc.hardware.camera.cacao@3.0.so',
            'system/lib/vendor.somc.hardware.camera.cacao@3.1.so',
            'system/lib64/vendor.somc.hardware.camera.cacao@3.1.so',
            'system/lib/vendor.somc.hardware.camera.cacao@3.2.so',
            'system/lib64/vendor.somc.hardware.camera.cacao@3.2.so',
            'system/lib/vendor.somc.hardware.camera.device@1.0.so',
            'system/lib64/vendor.somc.hardware.camera.device@1.0.so',
            'system/lib/vendor.somc.hardware.camera.provider@1.0.so',
            'system/lib64/vendor.somc.hardware.camera.provider@1.0.so',
        ): blob_fixup()
            # android.hidl.base@1.0 was folded into libhidlbase and no longer
            # exists as a library of its own.
            .replace_needed('android.hidl.base@1.0.so', 'libhidlbase.so')
            # libhidltransport and libhwbinder went the same way in Android 13.
            # Both only ever exported six symbols and none of these use any of
            # them, so the entries are what the build of the day put there
            # rather than a real dependency - drop them outright.
            .remove_needed('libhidltransport.so')
            .remove_needed('libhwbinder.so'),
        (
            'system/lib/libcacao_client.so',
            'system/lib64/libcacao_client.so',
            'system/lib/libcacao_process_ctrl_gateway.so',
            'system/lib64/libcacao_process_ctrl_gateway.so',
        ): blob_fixup()
            # Parcel::readIntPtr() went away as unused and Surface's
            # constructor grew a parameter; libcacao_shim/ has both.
            .add_needed('libcacao_shim.so'),
        (
            'system/lib/libcacao_client.so',
            'system/lib64/libcacao_client.so',
            'system/lib/libcacao_service.so',
            'system/lib64/libcacao_service.so',
        ): blob_fixup()
            # MemoryHeapBase stopped deriving virtually from BnMemoryHeap, so
            # the virtual base offsets these read out of its vtable are not
            # there any more and the sp<> they build lands on nothing.  Point
            # the constructor at the stand-in in libcacao_shim/, which still
            # has the inheritance; the name is the same length so the string
            # can be swapped in place.
            .binary_regex_replace(
                b'_ZN7android14MemoryHeapBaseC1E', b'_ZN7android14SomcMemoryHeapC1E'
            )
            .add_needed('libcacao_shim.so'),
        'vendor/lib/libsomc_alfortlpserv.so': blob_fixup()
            .add_needed('liblog.so'),
        # The bokeh engine builds GraphicBuffers and hands them to the EGL
        # driver, so it has to agree with the rest of the android 11 camera
        # blobs about what one looks like.  griffin and bahamut point
        # libsomc_{camerahal,chokoballpal} at libui-v34 because the current
        # GraphicBuffer breaks camerahal; leaving this one on the current libui
        # means the object is built to one layout and destroyed to the other,
        # and turning bokeh on kills the provider in ~GraphicBuffer.
        'vendor/lib/libmorpho_dual_camera.so': blob_fixup()
            .add_needed('libutils.so')
            .replace_needed('libui.so', 'libui-v34.so')
            # Its bokeh path reads a few bytes past the end of its own
            # buffers; libmorpho_pad/ says why that matters now and what the
            # replacements do.  The names are the same length so the strings
            # can be swapped in place, and each pattern keeps the NUL in front
            # so it cannot match the tail of mor_dc_dnn_Heap_malloc and the
            # two others that end the same way.
            .binary_regex_replace(b'\x00malloc\x00', b'\x00wa_mal\x00')
            .binary_regex_replace(b'\x00calloc\x00', b'\x00wa_cal\x00')
            .binary_regex_replace(b'\x00realloc\x00', b'\x00wa_real\x00')
            .add_needed('libmorpho_pad.so'),
        'vendor/etc/gps.conf': blob_fixup()
            .binary_regex_replace(b'\x92', b'\x27')
            .regex_replace('XTRA_CA_PATH=/usr/lib/ssl-1.1/certs', 'XTRA_CA_PATH=/system/etc/security/cacerts'),
        (
            'vendor/lib64/mediadrm/libwvdrmengine.so',
            'vendor/lib/mediadrm/libwvdrmengine.so',
            'vendor/lib64/libwvhidl.so',
            'vendor/lib/libwvhidl.so',
        ): blob_fixup()
            .add_needed('libcrypto_shim.so'),
        'vendor/etc/wfdconfig.xml': blob_fixup()
            .regex_replace('<AudioStreamInSuspend>0</AudioStreamInSuspend>', '<AudioStreamInSuspend>1</AudioStreamInSuspend>')
            .regex_replace('<HID>0</HID>', '<HID>1</HID>'),
        (
            'vendor/lib64/libdpps.so',
        ): blob_fixup()
            .replace_needed('libtinyxml2.so', 'libtinyxml2-v34.so'),
}  # fmt: skip

lib_fixups: lib_fixups_user_type = {
        **lib_fixups,
        libs_add_vendor_suffix: lib_fixup_vendor_suffix,
}

module = ExtractUtilsModule(
    'sm8150-common',
    'sony',
    blob_fixups=blob_fixups,
    lib_fixups=lib_fixups,
    namespace_imports=namespace_imports,
)

if __name__ == '__main__':
    utils = ExtractUtils.device(module)
    utils.run()
