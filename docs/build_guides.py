"""Генерирует руководство на трёх языках: docs/GUIDE_<lang>.md и steam/STEAM_<lang>.txt (BBCode для Steam).
Запуск: python build_guides.py   — правьте тексты только здесь, чтобы версии не расходились."""
import os, sys
sys.stdout.reconfigure(encoding="utf-8")

REPO = "https://github.com/Alexsander720/inscryption-gamepad-fix"
RELEASE = REPO + "/releases/latest"
ZIP = "InscryptionGamepadFix_v1.0.zip"
BUILD = "8988081"

L = {}

L["en"] = dict(
    steam_lang="english", name="English",
    title="Gamepad controls for Steam Deck and PC (no mouse needed)",
    short="Unofficial patch that switches on the console-style gamepad controls hidden in the PC build: D-pad navigation, A/B/X, "
          "trigger to end the turn. Made for Steam Deck. One-click installer, easy uninstall.",
    intro=["The console versions of Inscryption have proper gamepad controls. The PC build contains that code too, but it is switched off, "
           "so on Steam Deck you end up steering a cursor with the trackpad for every single action.",
           "This patch turns the console controls on and adds navigation in the places the game never built it for. "
           "The trackpad keeps working as a mouse, so you can still use it whenever something is awkward."],
    tested_h="What has been tested",
    tested=["Steam Deck (the native Linux version of the game), Steam build " + BUILD + ".",
            "Played mostly in Kaycee's Mod: several full runs, including Leshy's surrender at the end.",
            "Other modes (the three main-game acts played separately, the finale) were not tested one by one. See the limitations below."],
    ctrl_h="Controls",
    ctrl=[("D-pad / left stick", "Move between cards, slots and menu items"),
          ("A", "Select / play a card / press"),
          ("B", "Cancel; \"back\" in the Kaycee's Mod menus"),
          ("X", "Ability info of the selected card (press again for the next ability, again to close the rulebook)"),
          ("RT (or LT)", "End your turn, i.e. start the attack step"),
          ("LB / RB", "Cycle through the available targets. Use it when the D-pad is busy (walking around, the game's own navigation) or the thing you need is not reachable with it, e.g. Leshy's olive branch when he surrenders"),
          ("Right stick", "Camera; turn the rulebook pages"),
          ("Start", "Pause / menu")],
    ctrl_note="Touch the trackpad and the game switches to mouse mode. Press any gamepad button to switch back.",
    deck_h="Install on Steam Deck",
    deck=["Switch to Desktop Mode (Steam button → Power → Switch to Desktop).",
          "Download the archive %s from the Releases page and extract it (for example into Downloads)." % ZIP,
          "Close Inscryption. Open a terminal in the extracted folder (right click → Open Terminal Here) and run: sh install_deck.sh",
          "The installer checks your game version first and tells you what it did. Then return to Game Mode.",
          "Open Inscryption's page → the gamepad icon (Controller Settings) → choose the template with gamepad on the sticks and the right trackpad as mouse "
          "(file name controller_neptune_gamepad+mouse). Layouts that emulate keyboard and mouse will not work: the game never sees a gamepad."],
    pc_h="Install on PC (Windows)",
    pc=["Python 3 is required (python.org).", "Close the game, extract the archive and run install.bat.",
        "Use a normal gamepad (Xbox / PlayStation through Steam Input both work)."],
    un_h="Uninstall",
    un=["Run the installer again with --restore (Deck: sh install_deck.sh --restore, PC: install.bat --restore).",
        "Or use Steam: Properties → Installed Files → Verify integrity of game files. Backups of everything touched are kept next to the originals as *.gamepad_bak."],
    works_h="What works",
    works=["Main menu, pause menu and the whole of Kaycee's Mod menus.", "The table: hand, board, card choice, items.",
           "Walking around the cabin (look with the right stick, LB/RB cycles through objects), the clock, totems, the safe.",
           "Leshy's olive branch when he surrenders (LB/RB to select it, then A)."],
    not_h="What does not work / is awkward",
    notw=["This is an add-on on top of the game, not a rework: it guesses the neighbouring target from its position on screen. "
          "The cursor sometimes stops at an odd place; use LB/RB or the trackpad in those spots.",
          "Not tested separately: the individual acts of the main game, the finale, PC with a gamepad (it installs and runs, but has been played very little).",
          "A game update or \"Verify integrity of game files\" removes the patch; just run the installer again. "
          "If the game has been updated, the installer says so and changes nothing: the patch is built for Steam build " + BUILD + ".",
          "Saves and achievements are not touched, but it is wise to back up SaveFile.gwsave before you install anything."],
    how_h="How it works (short)",
    how=["The game's assets contain a ready console gamepad layout and the component that switches into gamepad mode; both are disabled. "
         "The installer enables them (a few bytes in 7 game files) and adds a small library, InscryptionGamepadNav.dll, which the game then calls every frame to handle screens that have no gamepad navigation of their own.",
         "No game files are distributed: the installer edits your own copy, after checking checksums of the originals. Everything is open source."],
    faq_h="FAQ",
    faq=[("Is it safe for my save and achievements?", "Yes, the patch touches only the game's code and input settings. The installer makes backups; saves are never modified."),
         ("Will Steam overwrite it?", "Steam restores the original files on an update or integrity check. Run the installer again after that."),
         ("It says my game version does not match.", "The patch only supports build " + BUILD + ". If Steam updated the game, wait for a new patch version on the GitHub page."),
         ("Can I use it with other mods?", "Probably, as long as they do not modify the same files. If the installer refuses because files differ, another mod changed them.")],
    links_h="Links",
    links=[("Download (GitHub Releases)", RELEASE), ("Source code and issues", REPO)],
    disc="Unofficial community patch. Not affiliated with Daniel Mullins Games or Devolver Digital. Use at your own risk.",
    t_btn="Button", t_act="Action",
)

L["ru"] = dict(
    steam_lang="russian", name="Русский",
    title="Управление геймпадом на Steam Deck и ПК (без мыши)",
    short="Неофициальный патч включает консольное управление геймпадом, спрятанное в ПК-версии: крестовина, A/B/X, триггер "
          "для конца хода. Сделан для Steam Deck. Установщик в одно действие, откат в одно действие.",
    intro=["В консольных версиях Inscryption есть нормальное управление геймпадом. В ПК-версии тот же код лежит внутри, но выключен, "
           "поэтому на Steam Deck каждое действие приходится делать курсором с тачпада.",
           "Патч включает консольное управление и добавляет навигацию там, где игра её не предусмотрела. "
           "Тачпад остаётся мышью, так что им по-прежнему можно пользоваться, когда где-то неудобно."],
    tested_h="Что проверено",
    tested=["Steam Deck (родная Linux-версия игры), сборка Steam " + BUILD + ".",
            "Играли в основном в моде Кейси (Kaycee's Mod): несколько полных забегов, включая сдачу Лешего в конце.",
            "Остальные режимы (акты основной игры по отдельности, финал) по одному не проверялись. См. ограничения ниже."],
    ctrl_h="Кнопки",
    ctrl=[("Крестовина / левый стик", "Двигаться между картами, слотами и пунктами меню"),
          ("A", "Выбрать / сыграть карту / нажать"),
          ("B", "Отмена; «назад» в меню мода Кейси"),
          ("X", "Справка по способностям выбранной карты (повторное нажатие — по следующей, ещё раз — закрыть книгу правил)"),
          ("RT (или LT)", "Закончить ход, то есть шаг нападения"),
          ("LB / RB", "Листать доступные цели по кругу. Нужно, когда крестовина занята (ходьба, собственная навигация игры) или нужное недоступно крестовиной, например оливковая ветвь Лешего, когда он сдаётся"),
          ("Правый стик", "Камера; листание страниц книги правил"),
          ("Start", "Пауза / меню")],
    ctrl_note="Тронули тачпад — игра переходит в режим мыши. Любая кнопка геймпада возвращает обратно.",
    deck_h="Установка на Steam Deck",
    deck=["Переключитесь в Режим рабочего стола (кнопка Steam → Питание → Переключиться на рабочий стол).",
          "Скачайте архив %s со страницы релизов и распакуйте его (например, в Загрузки)." % ZIP,
          "Закройте Inscryption. Откройте терминал в распакованной папке (ПКМ → Открыть терминал здесь) и выполните: sh install_deck.sh",
          "Установщик сначала проверит версию игры и сообщит, что сделал. После этого вернитесь в игровой режим.",
          "Откройте страницу Inscryption → значок геймпада (Настройки контроллера) → выберите шаблон, где геймпад на стиках, а правый тачпад работает как мышь "
          "(файл controller_neptune_gamepad+mouse, в русском Steam он называется «Геймпад с высокоточными осями»). "
          "Раскладки, эмулирующие клавиатуру и мышь, не подойдут: игра не увидит геймпад."],
    pc_h="Установка на ПК (Windows)",
    pc=["Нужен Python 3 (python.org).", "Закройте игру, распакуйте архив и запустите install.bat.",
        "Используйте обычный геймпад (Xbox / PlayStation через Steam Input подходят)."],
    un_h="Откат",
    un=["Запустите установщик с ключом --restore (Deck: sh install_deck.sh --restore, ПК: install.bat --restore).",
        "Или в Steam: Свойства → Установленные файлы → Проверить целостность файлов. Бэкапы всего изменённого лежат рядом с оригиналами как *.gamepad_bak."],
    works_h="Что работает",
    works=["Главное меню, пауза и всё меню мода Кейси.", "Стол: рука, поле, выбор карт, предметы.",
           "Ходьба по хижине (взгляд правым стиком, LB/RB листает предметы), часы, тотемы, сейф.",
           "Оливковая ветвь Лешего, когда он сдаётся (LB/RB — выбрать, потом A)."],
    not_h="Что не работает или неудобно",
    notw=["Это надстройка над игрой, а не переделка: навигатор угадывает соседнюю цель по положению на экране. "
          "Курсор иногда останавливается в неочевидном месте — в таких случаях LB/RB или тачпад.",
          "Отдельно не проверялись: акты основной игры по одному, финал, ПК с геймпадом (ставится и запускается, но играно очень мало).",
          "Обновление игры или «Проверить целостность файлов» убирает патч; просто запустите установщик заново. "
          "Если игра обновилась, установщик так и скажет и ничего не тронет: патч сделан под сборку Steam " + BUILD + ".",
          "Сохранения и достижения не затрагиваются, но копию SaveFile.gwsave перед установкой лучше сделать."],
    how_h="Как это устроено (коротко)",
    how=["В ассетах игры лежат готовая консольная раскладка геймпада и компонент переключения в режим геймпада; оба выключены. "
         "Установщик включает их (несколько байт в 7 файлах игры) и добавляет небольшую библиотеку InscryptionGamepadNav.dll, "
         "которую игра вызывает каждый кадр, чтобы обслуживать экраны без своей навигации геймпадом.",
         "Файлы игры не распространяются: установщик правит вашу копию, предварительно проверив контрольные суммы оригиналов. Весь код открыт."],
    faq_h="Вопросы и ответы",
    faq=[("Безопасно ли это для сохранений и достижений?", "Да, патч трогает только код игры и настройки ввода. Установщик делает бэкапы; сохранения не изменяются."),
         ("Steam это перезапишет?", "При обновлении или проверке целостности Steam вернёт оригинальные файлы. После этого запустите установщик заново."),
         ("Пишет, что версия игры не совпадает.", "Патч рассчитан только на сборку " + BUILD + ". Если Steam обновил игру, дождитесь новой версии патча на странице GitHub."),
         ("Работает ли с другими модами?", "Скорее всего да, если они не меняют те же файлы. Если установщик отказывается из-за различий в файлах, значит их изменил другой мод.")],
    links_h="Ссылки",
    links=[("Скачать (GitHub Releases)", RELEASE), ("Исходный код и обратная связь", REPO)],
    disc="Неофициальный патч сообщества. Не связан с Daniel Mullins Games и Devolver Digital. Использование на свой риск.",
    t_btn="Кнопка", t_act="Действие",
)

L["uk"] = dict(
    steam_lang="ukrainian", name="Українська",
    title="Керування геймпадом на Steam Deck і ПК (без миші)",
    short="Неофіційний патч вмикає консольне керування геймпадом, приховане в ПК-версії: хрестовина, A/B/X, тригер "
          "для кінця ходу. Зроблено для Steam Deck. Установник в одну дію, відкіт в одну дію.",
    intro=["У консольних версіях Inscryption є нормальне керування геймпадом. У ПК-версії той самий код лежить усередині, але вимкнений, "
           "тому на Steam Deck кожну дію доводиться робити курсором із тачпада.",
           "Патч вмикає консольне керування й додає навігацію там, де гра її не передбачила. "
           "Тачпад залишається мишею, тож ним, як і раніше, можна користуватися, коли десь незручно."],
    tested_h="Що перевірено",
    tested=["Steam Deck (рідна Linux-версія гри), збірка Steam " + BUILD + ".",
            "Грали здебільшого в моді Кейсі (Kaycee's Mod): кілька повних забігів, зокрема здача Лісовика наприкінці.",
            "Інші режими (акти основної гри окремо, фінал) по одному не перевірялися. Див. обмеження нижче."],
    ctrl_h="Кнопки",
    ctrl=[("Хрестовина / лівий стік", "Рухатися між картами, слотами та пунктами меню"),
          ("A", "Вибрати / зіграти карту / натиснути"),
          ("B", "Скасування; «назад» у меню мода Кейсі"),
          ("X", "Довідка про здібності вибраної карти (повторне натискання: наступна здібність, ще раз: закрити книгу правил)"),
          ("RT (або LT)", "Закінчити хід, тобто крок нападу"),
          ("LB / RB", "Гортати доступні цілі по колу. Потрібно, коли хрестовина зайнята (ходьба, власна навігація гри) або потрібне недосяжне нею, наприклад оливкова гілка Лісовика, коли він здається"),
          ("Правий стік", "Камера; гортання сторінок книги правил"),
          ("Start", "Пауза / меню")],
    ctrl_note="Торкнулися тачпада: гра переходить у режим миші. Будь-яка кнопка геймпада повертає назад.",
    deck_h="Встановлення на Steam Deck",
    deck=["Перемкніться в Режим робочого столу (кнопка Steam → Живлення → Перейти на робочий стіл).",
          "Завантажте архів %s зі сторінки релізів і розпакуйте його (наприклад, у Завантаження)." % ZIP,
          "Закрийте Inscryption. Відкрийте термінал у розпакованій теці (ПКМ → Відкрити термінал тут) і виконайте: sh install_deck.sh",
          "Установник спершу перевірить версію гри та повідомить, що зробив. Після цього поверніться в ігровий режим.",
          "Відкрийте сторінку Inscryption → значок геймпада (Налаштування контролера) → виберіть шаблон, де геймпад на стіках, а правий тачпад працює як миша "
          "(файл controller_neptune_gamepad+mouse). Розкладки, що емулюють клавіатуру й мишу, не підійдуть: гра не побачить геймпад."],
    pc_h="Встановлення на ПК (Windows)",
    pc=["Потрібен Python 3 (python.org).", "Закрийте гру, розпакуйте архів і запустіть install.bat.",
        "Використовуйте звичайний геймпад (Xbox / PlayStation через Steam Input підходять)."],
    un_h="Відкіт",
    un=["Запустіть установник із ключем --restore (Deck: sh install_deck.sh --restore, ПК: install.bat --restore).",
        "Або в Steam: Властивості → Встановлені файли → Перевірити цілісність файлів. Резервні копії всього зміненого лежать поруч з оригіналами як *.gamepad_bak."],
    works_h="Що працює",
    works=["Головне меню, пауза й усе меню мода Кейсі.", "Стіл: рука, поле, вибір карт, предмети.",
           "Ходьба хатиною (погляд правим стіком, LB/RB гортає предмети), годинник, тотеми, сейф.",
           "Оливкова гілка Лісовика, коли він здається (LB/RB: вибрати, потім A)."],
    not_h="Що не працює або незручно",
    notw=["Це надбудова над грою, а не переробка: навігатор вгадує сусідню ціль за положенням на екрані. "
          "Курсор іноді зупиняється в неочевидному місці. У таких випадках LB/RB або тачпад.",
          "Окремо не перевірялися: акти основної гри по одному, фінал, ПК із геймпадом (встановлюється й запускається, але награно дуже мало).",
          "Оновлення гри або «Перевірити цілісність файлів» прибирає патч; просто запустіть установник знову. "
          "Якщо гра оновилася, установник так і скаже й нічого не чіпатиме: патч зроблено під збірку Steam " + BUILD + ".",
          "Збереження й досягнення не зачіпаються, але копію SaveFile.gwsave перед встановленням краще зробити."],
    how_h="Як це влаштовано (коротко)",
    how=["В ассетах гри лежать готова консольна розкладка геймпада та компонент перемикання в режим геймпада; обидва вимкнені. "
         "Установник вмикає їх (кілька байтів у 7 файлах гри) і додає невелику бібліотеку InscryptionGamepadNav.dll, "
         "яку гра викликає щокадру, щоб обслуговувати екрани без власної навігації геймпадом.",
         "Файли гри не розповсюджуються: установник правит вашу копію, попередньо перевіривши контрольні суми оригіналів. Увесь код відкритий."],
    faq_h="Питання й відповіді",
    faq=[("Чи безпечно це для збережень і досягнень?", "Так, патч чіпає лише код гри та налаштування вводу. Установник робить резервні копії; збереження не змінюються."),
         ("Steam це перезапише?", "Під час оновлення або перевірки цілісності Steam поверне оригінальні файли. Після цього запустіть установник знову."),
         ("Пише, що версія гри не збігається.", "Патч розрахований лише на збірку " + BUILD + ". Якщо Steam оновив гру, дочекайтеся нової версії патча на сторінці GitHub."),
         ("Чи працює з іншими модами?", "Найімовірніше так, якщо вони не змінюють ті самі файли. Якщо установник відмовляється через відмінності у файлах, їх змінив інший мод.")],
    links_h="Посилання",
    links=[("Завантажити (GitHub Releases)", RELEASE), ("Вихідний код і зворотний зв'язок", REPO)],
    disc="Неофіційний патч спільноти. Не пов'язаний з Daniel Mullins Games та Devolver Digital. Використання на власний ризик.",
    t_btn="Кнопка", t_act="Дія",
)


def md(t):
    o = ["# Inscryption: " + t["title"], ""]
    o += [p + "\n" for p in t["intro"]]
    o += ["## " + t["tested_h"], ""] + ["- " + x for x in t["tested"]] + [""]
    o += ["## " + t["ctrl_h"], "", f"| {t['t_btn']} | {t['t_act']} |", "|---|---|"] + [f"| **{a}** | {b} |" for a, b in t["ctrl"]] + ["", t["ctrl_note"], ""]
    o += ["## " + t["deck_h"], ""] + [f"{i}. {x}" for i, x in enumerate(t["deck"], 1)] + [""]
    o += ["## " + t["pc_h"], ""] + [f"{i}. {x}" for i, x in enumerate(t["pc"], 1)] + [""]
    o += ["## " + t["un_h"], ""] + ["- " + x for x in t["un"]] + [""]
    o += ["## " + t["works_h"], ""] + ["- " + x for x in t["works"]] + [""]
    o += ["## " + t["not_h"], ""] + ["- " + x for x in t["notw"]] + [""]
    o += ["## " + t["how_h"], ""] + [p + "\n" for p in t["how"]]
    o += ["## " + t["faq_h"], ""]
    for q, a in t["faq"]:
        o += [f"**{q}**  ", a, ""]
    o += ["## " + t["links_h"], ""] + [f"- [{a}]({b})" for a, b in t["links"]] + ["", "*" + t["disc"] + "*", ""]
    return "\n".join(o)


def bb(t):
    o = [f"[h1]{t['title']}[/h1]", ""]
    o += [p + "\n" for p in t["intro"]]
    o += [f"[h2]{t['tested_h']}[/h2]", "[list]"] + [f"[*] {x}" for x in t["tested"]] + ["[/list]", ""]
    o += [f"[h2]{t['ctrl_h']}[/h2]", "[table noborder=0 equalcells=0]", f"[tr][th]{t['t_btn']}[/th][th]{t['t_act']}[/th][/tr]"]
    o += [f"[tr][td][b]{a}[/b][/td][td]{b}[/td][/tr]" for a, b in t["ctrl"]] + ["[/table]", "", t["ctrl_note"], ""]
    o += [f"[h2]{t['deck_h']}[/h2]", "[olist]"] + [f"[*] {x}" for x in t["deck"]] + ["[/olist]", ""]
    o += [f"[h2]{t['pc_h']}[/h2]", "[olist]"] + [f"[*] {x}" for x in t["pc"]] + ["[/olist]", ""]
    o += [f"[h2]{t['un_h']}[/h2]", "[list]"] + [f"[*] {x}" for x in t["un"]] + ["[/list]", ""]
    o += [f"[h2]{t['works_h']}[/h2]", "[list]"] + [f"[*] {x}" for x in t["works"]] + ["[/list]", ""]
    o += [f"[h2]{t['not_h']}[/h2]", "[list]"] + [f"[*] {x}" for x in t["notw"]] + ["[/list]", ""]
    o += [f"[h2]{t['how_h']}[/h2]"] + [p + "\n" for p in t["how"]]
    o += [f"[h2]{t['faq_h']}[/h2]"]
    for q, a in t["faq"]:
        o += [f"[b]{q}[/b]", a, ""]
    o += [f"[h2]{t['links_h']}[/h2]", "[list]"] + [f"[*] [url={b}]{a}[/url]" for a, b in t["links"]] + ["[/list]", "", f"[i]{t['disc']}[/i]", ""]
    return "\n".join(o)


here = os.path.dirname(os.path.abspath(__file__))
root = os.path.dirname(here)
for code, t in L.items():
    open(os.path.join(here, f"GUIDE_{code}.md"), "w", encoding="utf-8").write(md(t))
    open(os.path.join(root, "steam", f"STEAM_{code}.txt"), "w", encoding="utf-8").write(bb(t))
    open(os.path.join(root, "steam", f"STEAM_{code}_fields.txt"), "w", encoding="utf-8").write(
        f"НАЗВАНИЕ / TITLE:\n{t['title']}\n\nЯЗЫК / LANGUAGE (в форме Steam): {t['steam_lang']}\n\nОПИСАНИЕ / DESCRIPTION:\n{t['short']}\n\n"
        "КАТЕГОРИИ / CATEGORIES: Модификации или настройки (Mods or Tweaks), Основы игры (Game basics)\n")
    print("ok", code)
