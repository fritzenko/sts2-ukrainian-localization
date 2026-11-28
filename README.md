# Українська локалізація Slay the Spire 2

Повний український переклад **Slay the Spire 2** (v0.114.0+): додає мову `ukr` («Українська») як окрему мову в налаштуваннях гри з підтримкою кириличного шрифту, українських правил відмінювання числівників (SmartFormat `uk`) та 100% покриттям усіх 46 таблиць локалізації.

- **Steam Workshop**: https://steamcommunity.com/sharedfiles/filedetails/?id=3847093126
- **Автор**: Fritzenko
- **Не впливає на геймплей** (`affects_gameplay: false`)

## Що перекладено (v1.0.0)

Усі **46 із 46 таблиць** локалізації (**7 768 / 7 768** ключів оригіналу + `LANGUAGE_UKR` для вибору мови — **100%**):

- **Карти та бій**: `cards.json` (1 522), `powers.json` (969), `static_hover_tips.json` (110), `gameplay_ui.json` (106), `enchantments.json` (58), `intents.json` (32), `card_library.json` (31), `afflictions.json` (25), `orbs.json` (19), `card_keywords.json` (15), `combat_messages.json` (9), `vfx.json` (9), `card_selection.json` (8), `card_reward_ui.json` (3)
- **Реліквії та зілля**: `relics.json` (1 043), `potions.json` (143), `relic_collection.json` (9), `inspect_relic_screen.json` (4), `potion_lab.json` (4)
- **Події, Древні та лор**: `events.json` (842), `ancients.json` (468), `epochs.json` (297), `eras.json` (50), `timeline.json` (21), `acts.json` (6)
- **Монстри та зустрічі**: `monsters.json` (508), `encounters.json` (188), `bestiary.json` (17)
- **Меню, режими, персонажі та прогрес**: `main_menu_ui.json` (256), `settings_ui.json` (193), `characters.json` (137), `badges.json` (82), `achievements.json` (71), `credits.json` (64), `merchant_room.json` (64), `ascension.json` (58), `game_over_screen.json` (56), `run_history.json` (55), `map.json` (46), `ftues.json` (39), `modifiers.json` (35), `stats_screen.json` (33), `rest_site_ui.json` (27), `extensions.json` (21), `rich_presence.json` (10), `game_modes.json` (6)

## Як встановити

1. Підпишіться на мод у [Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3847093126).
2. Запустіть Slay the Spire 2 (при першому запуску з модами погодьтеся з попередженням про моди та перезапустіть гру).
3. Відкрийте **Settings -> Language** і виберіть **Українська**.

## Як редагувати переклад, перевіряти патчі та перезбирати мод

Папка репозиторію має лежати всередині директорії гри як `UkrainianLocalizationMod/` (поруч із `SlayTheSpire2.pck` та `data_sts2_windows_x86_64/`).

1. **Отримати свіжі англійські референси / перевірити патч гри:**
   ```powershell
   python check_game_update.py --update-ref
   ```
   Без прапорця `--update-ref` скрипт показує diff нових, змінених і зламаних ключів після оновлення Slay the Spire 2.
2. **Відредагувати переклад** у `localization/ukr/*.json`.
3. **Зібрати й перевірити мод** (компіляція DLL + SmartFormat/BBCode валідатор + пакування PCK v3 + деплой у `mods/UkrainianLocalization/`):
   ```powershell
   python build.py
   ```
4. **Оновити у Steam Workshop**: оновіть `changeNote` у `workshop/UkrainianLocalization/workshop.json` і запустіть `workshop/upload.bat` (потрібен завантажений [`sts2-mod-uploader`](https://github.com/megacrit/sts2-mod-uploader) у `workshop/uploader/`).
