using System;
using System.Collections.Generic;
using System.Reflection;
using HarmonyLib;
using MegaCrit.Sts2.Core.Localization;
using MegaCrit.Sts2.Core.Localization.Fonts;
using MegaCrit.Sts2.Core.Localization.Fonts.FontPathSets;
using MegaCrit.Sts2.Core.Logging;
using MegaCrit.Sts2.Core.Modding;

namespace UkrainianLocalization;

[ModInitializer(nameof(Initialize))]
public static class UkrainianLocalizationMod
{
    public const string LangCode = "ukr";
    public const string CultureCode = "uk";
    private const string HarmonyId = "community.ukrainian_localization";

    public static void Initialize()
    {
        try
        {
            if (LocManager.Languages.Contains(LangCode))
            {
                Log.Info("[UkrainianLocalization] Official 'ukr' language already present in game; skipping language/font registration.");
                return;
            }

            RegisterLanguageCode();
            RegisterCultureMapping();
            RegisterFontPathSet();
            PatchCompletionStatus();
            Log.Info("[UkrainianLocalization] Registered Ukrainian language ('ukr' -> 'uk') with Cyrillic font substitution and 100% completion status.");
        }
        catch (Exception ex)
        {
            Log.Error($"[UkrainianLocalization] Failed to initialize Ukrainian language support: {ex}");
        }
    }

    private static void RegisterLanguageCode()
    {
        if (!LocManager.Languages.Contains(LangCode))
        {
            int insertIdx = LocManager.Languages.IndexOf("tur");
            if (insertIdx >= 0)
            {
                LocManager.Languages.Insert(insertIdx + 1, LangCode);
            }
            else
            {
                LocManager.Languages.Add(LangCode);
            }
        }
    }

    private static void RegisterCultureMapping()
    {
        FieldInfo? field = typeof(LocManager).GetField(
            "_cultureCodeByLanguage",
            BindingFlags.Static | BindingFlags.NonPublic);

        if (field?.GetValue(null) is Dictionary<string, string> cultureMap)
        {
            cultureMap[LangCode] = CultureCode;
        }
        else
        {
            Log.Warn("[UkrainianLocalization] Could not locate LocManager._cultureCodeByLanguage.");
        }
    }

    private static void RegisterFontPathSet()
    {
        FieldInfo? mapField = typeof(FontManager).GetField(
            "_languageFontPathSets",
            BindingFlags.Static | BindingFlags.NonPublic);

        if (mapField?.GetValue(null) is Dictionary<string, FontPathSet> fontMap)
        {
            FontPathSet fontSet = fontMap.TryGetValue("rus", out FontPathSet? rusFont)
                ? rusFont
                : new RusFontPathSet();

            fontMap[LangCode] = fontSet;
        }
        else
        {
            Log.Warn("[UkrainianLocalization] Could not locate FontManager._languageFontPathSets.");
        }
    }

    private static void PatchCompletionStatus()
    {
        MethodInfo? target = typeof(LocManager).GetMethod(
            "LoadLocCompletionFile",
            BindingFlags.Instance | BindingFlags.NonPublic);
        MethodInfo? postfix = typeof(UkrainianLocalizationMod).GetMethod(
            nameof(OnLoadLocCompletionFilePostfix),
            BindingFlags.Static | BindingFlags.NonPublic);

        if (target != null && postfix != null)
        {
            Harmony harmony = new(HarmonyId);
            harmony.Patch(target, postfix: new HarmonyMethod(postfix));
        }
        else
        {
            Log.Warn("[UkrainianLocalization] Could not locate LocManager.LoadLocCompletionFile for completion patch.");
        }

        if (LocManager.Instance != null)
        {
            ApplyCompletionCount(LocManager.Instance);
        }
    }

    private static void OnLoadLocCompletionFilePostfix(LocManager __instance)
    {
        ApplyCompletionCount(__instance);
    }

    private static void ApplyCompletionCount(LocManager locManager)
    {
        FieldInfo? field = typeof(LocManager).GetField(
            "_languageKeyCount",
            BindingFlags.Instance | BindingFlags.NonPublic);

        if (field?.GetValue(locManager) is Dictionary<string, int> keyCounts &&
            keyCounts.TryGetValue("eng", out int engCount))
        {
            keyCounts[LangCode] = engCount;
        }
    }
}
