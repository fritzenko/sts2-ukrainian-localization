using System;
using System.Collections.Generic;
using System.IO;
using System.Text.Json;
using System.Text.RegularExpressions;
using SmartFormat.Core.Parsing;

if (args.Length < 2)
{
    Console.Error.WriteLine("Usage: Validator <engDir> <ukrDir>");
    return 1;
}

string engDir = args[0];
string ukrDir = args[1];

var parser = new Parser();
int errors = 0;
int checkedKeys = 0;
int totalFiles = 0;

var bbTagRegex = new Regex(@"\[(/?)(aqua|b|blue|center|font_size|gold|green|i|img|indent|jitter|lb|orange|pink|purple|rainbow|rb|red|shake|sine|thinky_dots|yellow)([= ][^\]]*)?\]", RegexOptions.Compiled);
var selfClosingTags = new HashSet<string> { "img", "lb", "rb" };

foreach (string ukrFile in Directory.GetFiles(ukrDir, "*.json"))
{
    totalFiles++;
    string fileName = Path.GetFileName(ukrFile);
    string engFile = Path.Combine(engDir, fileName);
    if (!File.Exists(engFile))
    {
        Console.Error.WriteLine($"[WARN] {fileName}: no matching English reference file");
        continue;
    }

    Dictionary<string, string>? engData;
    Dictionary<string, string>? ukrData;
    try
    {
        engData = JsonSerializer.Deserialize<Dictionary<string, string>>(File.ReadAllText(engFile));
        ukrData = JsonSerializer.Deserialize<Dictionary<string, string>>(File.ReadAllText(ukrFile));
    }
    catch (Exception ex)
    {
        Console.Error.WriteLine($"[ERROR] {fileName}: JSON parse error: {ex.Message}");
        errors++;
        continue;
    }

    if (engData == null || ukrData == null) continue;

    foreach (var (key, val) in ukrData)
    {
        checkedKeys++;
        if (!engData.ContainsKey(key) && !(fileName == "settings_ui.json" && key == "LANGUAGE_UKR"))
        {
            Console.Error.WriteLine($"[ERROR] {fileName} :: {key}: key not found in English table");
            errors++;
        }

        if (!key.StartsWith("EXTENSION.") && fileName != "rich_presence.json")
        {
            try
            {
                parser.ParseFormat(val);
            }
            catch (ParsingErrors pe)
            {
                Console.Error.WriteLine($"[ERROR] {fileName} :: {key}: SmartFormat syntax error: {pe.Message}");
                errors++;
            }
        }

        // Check balanced BBCode tags
        var stack = new Stack<string>();
        foreach (Match m in bbTagRegex.Matches(val))
        {
            bool isClose = m.Groups[1].Value == "/";
            string tag = m.Groups[2].Value;
            if (selfClosingTags.Contains(tag)) continue;
            if (!isClose)
            {
                stack.Push(tag);
            }
            else
            {
                if (stack.Count == 0 || stack.Peek() != tag)
                {
                    Console.Error.WriteLine($"[ERROR] {fileName} :: {key}: mismatched BBCode closing tag [/{tag}]");
                    errors++;
                }
                else
                {
                    stack.Pop();
                }
            }
        }
        if (stack.Count > 0)
        {
            Console.Error.WriteLine($"[ERROR] {fileName} :: {key}: unclosed BBCode tag(s): {string.Join(", ", stack)}");
            errors++;
        }

        // Check plural(uk) has exactly 3 pipe-separated forms at top level of its format
        int idx = 0;
        while ((idx = val.IndexOf(":plural(uk):", idx, StringComparison.Ordinal)) >= 0)
        {
            int start = idx + ":plural(uk):".Length;
            int depth = 0;
            int pipes = 0;
            int pos = start;
            while (pos < val.Length)
            {
                char c = val[pos];
                if (c == '{') depth++;
                else if (c == '}')
                {
                    if (depth == 0) break;
                    depth--;
                }
                else if (c == '|' && depth == 0) pipes++;
                pos++;
            }
            if (pipes != 2)
            {
                Console.Error.WriteLine($"[ERROR] {fileName} :: {key}: plural(uk) must have 3 forms (2 pipes), got {pipes + 1} in {val.Substring(idx, Math.Min(60, pos - idx))}");
                errors++;
            }
            idx = pos;
        }
    }
}

Console.WriteLine($"Validated {checkedKeys} keys across {totalFiles} files. Errors: {errors}");
return errors == 0 ? 0 : 1;
