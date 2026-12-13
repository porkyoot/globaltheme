"""Telegram Desktop / Materialgram `.tdesktop-palette` builder."""

from __future__ import annotations

_PALETTE_SPEC_RAW = """
windowBg=@bg windowFg=@fg windowBgOver=@s_low
windowBgRipple=@s_high windowFgOver=@fg windowSubTextFg=@sub
windowSubTextFgOver=@fg windowBoldFg=@fg windowBoldFgOver=@fg
windowBgActive=@pri windowFgActive=@on_pri windowActiveTextFg=@pri
windowShadowFg=#000000 windowShadowFgFallback=@bg shadowFg=#00000033
slideFadeOutBg=#0000003c slideFadeOutShadowFg=#000000
imageBg=@bg imageBgTransparent=@bg
activeButtonBg=@pri activeButtonBgOver=@sec activeButtonBgRipple=@pri_c
activeButtonFg=@on_pri activeButtonFgOver=@on_pri
activeButtonSecondaryFg=@on_pri_c activeButtonSecondaryFgOver=@on_pri_c
activeLineFg=@pri activeLineFgError=@err
lightButtonBg=@s_mid lightButtonBgOver=@s_high lightButtonBgRipple=@s_top
lightButtonFg=@pri lightButtonFgOver=@pri
attentionButtonFg=@err attentionButtonFgOver=@err
attentionButtonBgOver=@err_c:66 attentionButtonBgRipple=@err_c
outlineButtonBg=windowBg outlineButtonBgOver=@s_low
outlineButtonOutlineFg=@pri outlineButtonBgRipple=@s_high
menuBg=@s_mid menuBgOver=@s_high menuBgRipple=@s_top
menuIconFg=@sub menuIconFgOver=@pri menuSubmenuArrowFg=@sub
menuFgDisabled=@out menuSeparatorFg=@out_v
scrollBarBg=@out:88 scrollBarBgOver=@sub:cc
scrollBg=#00000000 scrollBgOver=#00000000
smallCloseIconFg=@sub smallCloseIconFgOver=@fg
radialFg=@on_pri radialBg=#00000056
placeholderFg=@sub placeholderFgActive=@out
inputBorderFg=@out_v filterInputBorderFg=@pri
filterInputActiveBg=@s_high filterInputInactiveBg=@s_low
checkboxFg=@out sliderBgInactive=@s_top sliderBgActive=@pri
tooltipBg=@s_top tooltipFg=@fg tooltipBorderFg=@out_v
titleBg=@s_low titleBgActive=@s_mid titleButtonBg=titleBg
titleButtonFg=@sub titleButtonBgOver=@s_high titleButtonFgOver=@fg
titleButtonBgActive=titleBgActive titleButtonFgActive=@fg
titleButtonBgActiveOver=@s_high titleButtonFgActiveOver=@fg
titleButtonCloseBg=titleButtonBg titleButtonCloseFg=titleButtonFg
titleButtonCloseBgOver=@err titleButtonCloseFgOver=@on_err
titleButtonCloseBgActive=titleButtonBgActive titleButtonCloseFgActive=titleButtonFgActive
titleButtonCloseBgActiveOver=@err titleButtonCloseFgActiveOver=@on_err
titleFg=@sub titleFgActive=@fg
trayCounterBg=@pri trayCounterBgMute=@out trayCounterFg=@on_pri
trayCounterBgMacInvert=@fg trayCounterFgMacInvert=@bg
layerBg=#0000007f cancelIconFg=@sub cancelIconFgOver=@fg
boxBg=@s_mid boxTextFg=windowFg boxTextFgGood=@succ
boxTextFgError=@err boxTitleFg=@fg boxSearchBg=@s_low
boxTitleAdditionalFg=@sub boxTitleCloseFg=cancelIconFg
boxTitleCloseFgOver=cancelIconFgOver boxDividerBg=@s_low boxDividerFg=@out_v
dialogsBg=@bg dialogsNameFg=@fg dialogsChatIconFg=@sec
dialogsDateFg=@sub dialogsTextFg=@sub dialogsTextFgService=@sec
dialogsDraftFg=@err dialogsVerifiedIconBg=@pri dialogsVerifiedIconFg=@on_pri
dialogsSendingIconFg=@sub dialogsSentIconFg=@ter
dialogsUnreadBg=@pri dialogsUnreadBgMuted=@out dialogsUnreadFg=@on_pri
dialogsOnlineBadgeFg=@ter dialogsOnlineBadgeFgActive=@ter
dialogsBgOver=@s_low dialogsNameFgOver=@fg dialogsChatIconFgOver=@sec
dialogsDateFgOver=@sub dialogsTextFgOver=@sub dialogsTextFgServiceOver=@sec
dialogsDraftFgOver=@err dialogsVerifiedIconBgOver=@pri
dialogsVerifiedIconFgOver=@on_pri dialogsSendingIconFgOver=@sub
dialogsSentIconFgOver=@ter dialogsUnreadBgOver=@pri
dialogsUnreadBgMutedOver=@out dialogsUnreadFgOver=@on_pri
dialogsBgActive=@sec_c dialogsNameFgActive=@on_sec_c
dialogsChatIconFgActive=@sec dialogsDateFgActive=@on_sec_c
dialogsTextFgActive=@on_sec_c dialogsTextFgServiceActive=@pri
dialogsDraftFgActive=@err dialogsVerifiedIconBgActive=@pri
dialogsVerifiedIconFgActive=@on_pri dialogsSendingIconFgActive=@on_sec_c
dialogsSentIconFgActive=@ter dialogsUnreadBgActive=@pri
dialogsUnreadBgMutedActive=@out dialogsUnreadFgActive=@on_pri
dialogsRippleBg=@s_high dialogsRippleBgActive=@pri_c
dialogsForwardBg=dialogsBgActive dialogsForwardFg=dialogsNameFgActive
searchedBarBg=@s_low searchedBarFg=@sub topBarBg=@s_low
emojiPanBg=@bg emojiPanCategories=@s_low emojiPanHeaderFg=@sub
emojiPanHeaderBg=@bg emojiIconFg=@sub emojiIconFgActive=@pri
historyComposeAreaBg=@s_low historyComposeAreaFg=@fg
historyComposeAreaFgService=@sub historyComposeIconFg=@sub
historyComposeIconFgOver=@pri historySendIconFg=@pri
historySendIconFgOver=@sec historyPinnedBg=@s_low
historyReplyBg=historyComposeAreaBg historyReplyIconFg=@pri
historyReplyCancelFg=@sub historyReplyCancelFgOver=@fg
msgInBg=@s_mid msgInBgSelected=@sec_c
msgOutBg=@pri_c msgOutBgSelected=@pri
msgSelectOverlay=@sec_c:66 msgStickerOverlay=@sec_c:66
msgInServiceFg=@sec msgInServiceFgSelected=@sec
msgOutServiceFg=@on_pri_c msgOutServiceFgSelected=@on_pri
msgInShadow=#00000000 msgInShadowSelected=#00000000
msgOutShadow=#00000000 msgOutShadowSelected=#00000000
msgInDateFg=@sub msgInDateFgSelected=@on_sec_c
msgOutDateFg=@on_pri_c:cc msgOutDateFgSelected=@on_pri
msgServiceFg=@fg msgServiceBg=@s_high:cc msgServiceBgSelected=@sec_c:cc
msgInReplyBarColor=@sec msgInReplyBarSelColor=@sec
msgOutReplyBarColor=@pri msgOutReplyBarSelColor=@on_pri
msgInMonoFg=@ter msgOutMonoFg=@ter
msgInMonoFgSelected=@ter msgOutMonoFgSelected=@on_pri
historyTextInFg=@fg historyTextInFgSelected=@on_sec_c
historyTextOutFg=@on_pri_c historyTextOutFgSelected=@on_pri
historyLinkInFg=@sec historyLinkInFgSelected=@sec
historyLinkOutFg=@pri historyLinkOutFgSelected=@on_pri
historyFileNameInFg=@fg historyFileNameInFgSelected=@on_sec_c
historyFileNameOutFg=@on_pri_c historyFileNameOutFgSelected=@on_pri
historyOutIconFg=@ter historyOutIconFgSelected=@on_pri
historyIconFgInverted=@fg historySendingOutIconFg=@on_pri_c
historySendingInIconFg=@sub historySendingInvertedIconFg=@fg
historyUnreadBarBg=@s_low historyUnreadBarBorder=#00000000
historyUnreadBarFg=@pri
msgFileInBg=@sec msgFileInBgOver=@pri msgFileInBgSelected=@sec
msgFileOutBg=@pri msgFileOutBgOver=@sec msgFileOutBgSelected=@on_pri
msgFile1Bg=@sec msgFile1BgDark=@sec_c
msgFile1BgOver=@sec msgFile1BgSelected=@sec
msgFile2Bg=@ter msgFile2BgDark=@ter_c
msgFile2BgOver=@ter msgFile2BgSelected=@ter
msgFile3Bg=@err msgFile3BgDark=@err_c
msgFile3BgOver=@err msgFile3BgSelected=@err
msgFile4Bg=@pri msgFile4BgDark=@pri_c
msgFile4BgOver=@pri msgFile4BgSelected=@pri
historyPeer1NameFg=@err historyPeer1NameFgSelected=@err
historyPeer1UserpicBg=@err historyPeer2NameFg=@ter
historyPeer2NameFgSelected=@ter historyPeer2UserpicBg=@ter
historyPeer3NameFg=@yel historyPeer3NameFgSelected=@yel
historyPeer3UserpicBg=@yel historyPeer4NameFg=@sec
historyPeer4NameFgSelected=@sec historyPeer4UserpicBg=@sec
historyPeer5NameFg=@mau historyPeer5NameFgSelected=@mau
historyPeer5UserpicBg=@mau historyPeer6NameFg=@pri
historyPeer6NameFgSelected=@pri historyPeer6UserpicBg=@pri
historyPeer7NameFg=@tea historyPeer7NameFgSelected=@tea
historyPeer7UserpicBg=@tea historyPeer8NameFg=@pea
historyPeer8NameFgSelected=@pea historyPeer8UserpicBg=@pea
historyPeerUserpicFg=@fg historyPeerArchiveUserpicBg=@out
historyPeerSavedMessagesBg=@pri historyPeerSavedMessagesBg2=@sec
sideBarBg=@s_low sideBarBgActive=@sec_c sideBarBgRipple=@s_high
sideBarTextFg=@sub sideBarTextFgActive=@pri
sideBarIconFg=@sub sideBarIconFgActive=@pri
sideBarBadgeBg=@pri sideBarBadgeBgMuted=@out sideBarBadgeFg=@on_pri
profileVerifiedCheckBg=@pri profileVerifiedCheckFg=@on_pri
overviewCheckBgActive=@pri overviewCheckFgActive=@on_pri
notificationBg=@s_mid toastBg=@s_top:e6 toastFg=@fg
"""


def _extract_role_map(c: dict[str, str]) -> dict[str, str]:
    ter = c["tertiary"]
    pri = c["primary"]
    sec = c["secondary"]
    return {
        "bg": c["background"],
        "fg": c["onSurface"],
        "sub": c["onSurfaceVariant"],
        "s_low": c["surfaceContainerLow"],
        "s_mid": c["surfaceContainer"],
        "s_high": c["surfaceContainerHigh"],
        "s_top": c["surfaceContainerHighest"],
        "pri": pri,
        "on_pri": c["onPrimary"],
        "pri_c": c["primaryContainer"],
        "on_pri_c": c["onPrimaryContainer"],
        "sec": sec,
        "sec_c": c["secondaryContainer"],
        "on_sec_c": c["onSecondaryContainer"],
        "ter": ter,
        "ter_c": c["tertiaryContainer"],
        "err": c["error"],
        "err_c": c["errorContainer"],
        "on_err": c["onError"],
        "out": c["outline"],
        "out_v": c["outlineVariant"],
        "succ": c.get("success", ter),
        "yel": c.get("yellow", ter),
        "mau": c.get("mauve", pri),
        "tea": c.get("teal", sec),
        "pea": c.get("peach", pri),
    }


def _resolve_value(spec: str, roles: dict[str, str]) -> str:
    if not spec.startswith("@"):
        return spec
    parts = spec[1:].split(":", 1)
    alpha = parts[1] if len(parts) > 1 else ""
    return f"#{roles[parts[0]]}{alpha}"


def build_tdesktop_palette(theme_name: str, c: dict[str, str]) -> str:
    roles = _extract_role_map(c)
    header = f"// Auto-generated by globaltheme ({theme_name}) — M3 Expressive Materialgram Theme\n"
    entries = [token.split("=", 1) for token in _PALETTE_SPEC_RAW.split()]
    return header + "\n".join(f"{k}: {_resolve_value(v, roles)};" for k, v in entries) + "\n"
