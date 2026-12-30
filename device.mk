#
# Copyright (C) 2023 The LineageOS Project
#
# SPDX-License-Identifier: Apache-2.0
#

# Inherit from mt6895-common
$(call inherit-product, device/xiaomi/mt6895-common/mt6895.mk)

# Fastboot package
PRODUCT_BUILD_SUPER_PARTITION := true
PRODUCT_FASTBOOT_TEMPLATE_ZIP := $(LOCAL_PATH)/prebuilts/fastboot.zip
PRODUCT_FASTBOOT_IMAGES_PATH := images

# Call the MiuiCamera setup
$(call inherit-product-if-exists, vendor/xiaomi/miuicamera-xaga/device.mk)

# Display
$(call soong_config_set_bool,surfaceflinger,register_displayservice,true)

# FM Radio
PRODUCT_PACKAGES += \
    FMRadio

# NFC
PRODUCT_PACKAGES += \
    com.android.nfc_extras \
    Tag

PRODUCT_PACKAGES += \
    android.hardware.nfc-service.nxp

$(foreach sku, xaga xagapro, \
    $(eval PRODUCT_COPY_FILES += \
        frameworks/native/data/etc/android.hardware.nfc.ese.xml:$(TARGET_COPY_OUT_ODM)/etc/permissions/sku_$(sku)/android.hardware.nfc.ese.xml \
        frameworks/native/data/etc/android.hardware.nfc.hce.xml:$(TARGET_COPY_OUT_ODM)/etc/permissions/sku_$(sku)/android.hardware.nfc.hce.xml \
        frameworks/native/data/etc/android.hardware.nfc.hcef.xml:$(TARGET_COPY_OUT_ODM)/etc/permissions/sku_$(sku)/android.hardware.nfc.hcef.xml \
        frameworks/native/data/etc/android.hardware.nfc.uicc.xml:$(TARGET_COPY_OUT_ODM)/etc/permissions/sku_$(sku)/android.hardware.nfc.uicc.xml \
        frameworks/native/data/etc/android.hardware.nfc.xml:$(TARGET_COPY_OUT_ODM)/etc/permissions/sku_$(sku)/android.hardware.nfc.xml \
        frameworks/native/data/etc/android.hardware.se.omapi.ese.xml:$(TARGET_COPY_OUT_ODM)/etc/permissions/sku_$(sku)/android.hardware.se.omapi.ese.xml \
        frameworks/native/data/etc/android.hardware.se.omapi.uicc.xml:$(TARGET_COPY_OUT_ODM)/etc/permissions/sku_$(sku)/android.hardware.se.omapi.uicc.xml \
        frameworks/native/data/etc/com.android.nfc_extras.xml:$(TARGET_COPY_OUT_ODM)/etc/permissions/sku_$(sku)/com.android.nfc_extras.xml \
        frameworks/native/data/etc/com.nxp.mifare.xml:$(TARGET_COPY_OUT_ODM)/etc/permissions/sku_$(sku)/com.nxp.mifare.xml))

# Overlay
PRODUCT_PACKAGES += \
    FrameworksResXaga \
    FrameworksResXagaPro \
    NfcOverlayXaga \
    NfcOverlayXagaPro \
    SettingsProviderOverlayXagaCn \
    SettingsProviderOverlayXaga \
    SettingsProviderOverlayXagaIn \
    SettingsProviderOverlayXagaPro \
    SystemUIResXaga \
    WifiOverlayXaga \
    WifiOverlayXagaCn \
    WifiOverlayXagaIn \
    WifiOverlayXagaPro

# Rootdir
PRODUCT_PACKAGES += \
    init.project.rc \
    init.xaga.rc

# Display
# Aristotle (13T VNDK 202504) composer3 / allocator V2 / PQ AIDL stack.
# The LCD panel XMLs/LUTs are adapted from 13T's schema to xaga's panels.
PRODUCT_COPY_FILES += \
    $(call find-copy-subdir-files,*,device/xiaomi/xaga/configs/display/vendor,$(TARGET_COPY_OUT_VENDOR)) \
    $(call find-copy-subdir-files,*,device/xiaomi/xaga/configs/display/odm,$(TARGET_COPY_OUT_ODM)) \
    $(call find-copy-subdir-files,*,device/xiaomi/xaga/configs/display/product,$(TARGET_COPY_OUT_PRODUCT))

PRODUCT_COPY_FILES += \
    device/xiaomi/xaga/configs/display/odm/etc/l16_36_02_0b_dsc_vdo_pq.xml:$(TARGET_COPY_OUT_ODM)/etc/l16_42_02_0a_dsc_vdo_pq.xml

# Camera parameter file (not valid standalone XML; installed as prebuilt_etc)
PRODUCT_PACKAGES += \
    gma_custom.xml

# Shipping API Level
PRODUCT_SHIPPING_API_LEVEL := 31

# Sku properties
PRODUCT_COPY_FILES += \
    $(call find-copy-subdir-files,*,$(LOCAL_PATH)/sku/properties/,$(TARGET_COPY_OUT_ODM)/etc)

# Soong namespaces
PRODUCT_SOONG_NAMESPACES += \
    $(LOCAL_PATH) \
    device/xiaomi/xaga-vndk202504

# Audio
# Compatibility shim that exposes Aristotle's mtk_speech_enh parser under the
# C symbol expected by the AP-side Aurisys capture path.
PRODUCT_PACKAGES += \
    lib_speech_enh

# Inherit the proprietary files
$(call inherit-product, vendor/xiaomi/xaga/xaga-vendor.mk)
$(call inherit-product, vendor/xiaomi/xaga-vndk202504/xaga-vndk202504-vendor.mk)
