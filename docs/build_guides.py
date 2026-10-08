"""Generate Markdown guides and Steam BBCode from one set of translations.

Run: python docs/build_guides.py
Edit the translations here; GUIDE_*, STEAM_* and section files are generated.
"""
import json
from pathlib import Path
import re

REPO = "https://github.com/Alexsander720/inscryption-gamepad-fix"
RELEASE = REPO + "/releases/latest"
ZIP = "InscryptionGamepadFix_v1.0.zip"
BUILD = "8988081"
DECK_INSTALL = "\n\n```sh\nsh install_deck.sh\n```"
DECK_RESTORE = "```sh\nsh install_deck.sh --restore\n```"
PC_RESTORE = "```bat\ninstall.bat --restore\n```"

L = {}

L["en"] = dict(
    steam_lang="english", name="English",
    title="Inscryption: gamepad controls on Steam Deck and PC",
    short="Enable Inscryption's built-in gamepad controls and add navigation for menus and objects. Installation, controls and troubleshooting for Steam Deck and Windows. Tested mainly in Kaycee's Mod on Steam Deck.",
    overview_h="What the patch does",
    intro=[
        "Inscryption's PC build contains console-style gamepad controls, but they are disabled. This unofficial patch enables them and adds navigation for menus and objects that lack gamepad support.",
        "You can select and play cards, browse menus and end your turn with a gamepad. The trackpad still works as a mouse when you need it.",
    ],
    download=f"**Download:** [{ZIP}]({RELEASE}) from GitHub Releases. Use the release archive, rather than GitHub's Source code download.",
    before_h="Before you install",
    before=[
        f"Supported game version: **Steam build {BUILD}**. The installer checks the game files against checksums for this build before applying the patch.",
        "On Steam Deck, use the **native Linux version**. These instructions do not cover running the Windows version through Proton.",
        "Close Inscryption before installing or removing the patch.",
        "Back up your saves, including `SaveFile.gwsave`. The installer backs up modified game files, not your saves.",
    ],
    deck_h="Install on Steam Deck",
    deck=[
        "Switch to Desktop Mode: **Steam → Power → Switch to Desktop**.",
        f"Download [{ZIP}]({RELEASE}) and extract it, for example into Downloads.",
        "Open a terminal in the extracted folder: **right click → Open Terminal Here**. Run:" + DECK_INSTALL,
        "Wait for the installer to finish successfully, then return to Gaming Mode. If it reports an error, see Troubleshooting below.",
        "Open Inscryption in your library and select the **controller icon → Controller Settings**. Choose a gamepad layout and set the **right trackpad to act as a mouse**. A layout that sends only keyboard and mouse input will not activate gamepad mode.",
        "Launch the game and press a gamepad button. Check that the D-pad moves between menu items and A selects one.",
    ],
    pc_h="Install on Windows",
    pc=[
        "Install [Python 3](https://www.python.org/downloads/). Enable the Python launcher or add Python to PATH so the installer can find it.",
        f"Download [{ZIP}]({RELEASE}), extract it and close the game.",
        "Run `install.bat` from the extracted folder and wait for the success message.",
        "Connect your controller and use a gamepad layout in Steam Input. For PlayStation controllers, configure Steam Input to send gamepad input.",
        "Launch the game and check the main menu controls. Windows playtesting has been limited; see Tested coverage and limitations.",
    ],
    ctrl_h="Controls", t_btn="Button", t_act="Action",
    ctrl=[
        ("D-pad / left stick", "Move between cards, board slots and menu items; move around the cabin where supported"),
        ("A", "Confirm, select an object or play a card"),
        ("B", "Cancel; go back in Kaycee's Mod menus"),
        ("X", "Show information about the selected card's abilities; press again to cycle through its available icons"),
        ("RT / LT", "End your turn and start the attack phase"),
        ("LB / RB", "Cycle through selectable objects, including those the D-pad cannot reach"),
        ("Right stick", "Look around; turn pages in the rulebook"),
        ("Start / Menu", "Open the pause menu"),
    ],
    ctrl_notes=[
        "Button names follow the Xbox / Steam Deck layout. On PlayStation controllers, use the corresponding buttons in your Steam Input layout.",
        "**If the D-pad cannot reach an object:** select it with LB / RB, then press A. This also helps when the D-pad is being used for movement.",
        "Using the trackpad as a mouse switches the game to mouse mode. Press a gamepad button to return to gamepad mode.",
    ],
    tested_h="Tested coverage and limitations",
    tested=[
        f"The author's main playtesting was on **Steam Deck, native Linux version, build {BUILD}**: several complete Kaycee's Mod runs.",
        "Reported working: the main menu, pause menu, Kaycee's Mod menus, card selection and play, items, and interactions in the cabin, including the clock, totems and safe.",
        "The individual story acts and finale have not been fully tested. Windows installation and launch were checked, but playtesting there has been limited.",
        "Navigation uses objects' positions on screen. Selection can occasionally move to an unexpected object; try LB / RB or the trackpad.",
        "Compatibility with other mods has not been verified. Mods that change the same files may prevent installation or affect controls.",
    ],
    faq_h="Troubleshooting",
    faq=[
        ("The installer cannot find the game.", "In Steam, open **Inscryption → Properties → Installed Files → Browse** to locate the game folder. From a terminal in the extracted patch folder, specify that path:\n\nSteam Deck:\n\n```sh\nsh install_deck.sh --game \"/path/to/Inscryption\"\n```\n\nWindows:\n\n```bat\ninstall.bat --game \"C:\\path\\to\\Inscryption\"\n```\n\nReplace the example with your actual path, keeping the quotes."),
        ("The game files do not match the supported version.", f"Possible causes include a different game build, files changed by another mod, or a damaged installation. The installer stops before applying the patch. Check your version and mods first. If you use Steam's **Verify integrity of game files**, it restores modified game files and may remove other mods too. If your build differs from {BUILD}, wait for a compatible patch release."),
        ("The patch is installed, but the buttons do nothing.", "Check that Steam Input sends gamepad input. A keyboard-and-mouse layout will not activate these controls. On Steam Deck, also check that you are using the native Linux version. Press a gamepad button after using the trackpad."),
        ("Installation stopped with a partial-installation error.", "Close the game and use the removal commands below to restore the backed-up files. Keep the error message when reporting the problem on GitHub."),
        ("The controls disappeared after an update or file verification.", "Steam may have restored the original files. Run the installer again; it will check compatibility before applying the patch. If the game files no longer match, wait for a compatible patch release."),
        ("Does the patch change saves or achievements?", "The installer modifies game files and adds a navigation library. It does not edit saves or achievement data. This is not a guarantee against every possible in-game issue; keep a save backup."),
    ],
    un_h="Remove the patch",
    un_intro="Close Inscryption. From a terminal in the extracted patch folder, run the command for your platform:",
    un_note="The installer restores files from backups named `*.gamepad_bak` beside the modified game files and removes the navigation library. If you specified `--game` when installing, include the same path when restoring. Use this method before updating the game; backups belong to the version you patched.",
    un_steam="Alternatively, use **Steam → Inscryption → Properties → Installed Files → Verify integrity of game files** to restore Steam's current game files. This may also remove changes made by other mods.",
    how_h="How it works and useful links",
    how=[
        "The patch enables the existing gamepad layout in seven asset files, modifies `Assembly-CSharp.dll` and adds `InscryptionGamepadNav.dll` for extra navigation.",
        "No original game files are distributed. The installer modifies your installed copy; its code and the navigation source are available on GitHub.",
    ],
    links=[("Download the patch", RELEASE), ("Source code", REPO), ("Report a problem", REPO + "/issues")],
    disc="Unofficial community patch. Not affiliated with Daniel Mullins Games or Devolver Digital. Use at your own risk.",
    field_labels=("TITLE", "LANGUAGE", "DESCRIPTION", "CATEGORIES", "SECTION FILES"),
    categories="Mods or Tweaks; Game Basics",
)

L["ru"] = dict(
    steam_lang="russian", name="Русский",
    title="Inscryption: управление геймпадом на Steam Deck и ПК",
    short="Патч включает встроенное управление геймпадом и добавляет навигацию по меню и объектам. Установка, кнопки и решение проблем на Steam Deck и Windows. Основная проверка — в Kaycee's Mod на Steam Deck.",
    overview_h="Что делает патч",
    intro=[
        "В ПК-версии Inscryption есть консольное управление геймпадом, но оно отключено. Этот неофициальный патч включает его и добавляет навигацию по меню и объектам, для которых её не было.",
        "Геймпадом можно выбирать и разыгрывать карты, перемещаться по меню и завершать ход. Тачпад по-прежнему работает как мышь и пригодится, если какой-то объект неудобно выбрать кнопками.",
    ],
    download=f"**Скачать:** [{ZIP}]({RELEASE}) на странице GitHub Releases. Нужен архив релиза, а не архив исходного кода Source code.",
    before_h="Перед установкой",
    before=[
        f"Поддерживаемая версия игры: **сборка Steam {BUILD}**. Перед установкой патч сверяет файлы игры с контрольными суммами этой сборки.",
        "На Steam Deck нужна **версия игры для Linux**. Запуск Windows-версии через Proton в этом руководстве не рассматривается.",
        "Закройте Inscryption перед установкой или удалением патча.",
        "Сделайте копию сохранений, в том числе `SaveFile.gwsave`. Установщик сохраняет копии изменяемых файлов игры, а не ваших сохранений.",
    ],
    deck_h="Установка на Steam Deck",
    deck=[
        "Перейдите в режим рабочего стола: **Steam → Питание → Переключиться на рабочий стол**.",
        f"Скачайте [{ZIP}]({RELEASE}) и распакуйте его, например в папку «Загрузки».",
        "Откройте терминал в распакованной папке: **правая кнопка мыши → Открыть терминал здесь**. Выполните:" + DECK_INSTALL,
        "Дождитесь сообщения об успешной установке и вернитесь в игровой режим. Если появилась ошибка, смотрите раздел «Решение проблем» ниже.",
        "Откройте Inscryption в библиотеке, затем **значок геймпада → Настройки контроллера**. Выберите раскладку геймпада и назначьте **правому тачпаду управление мышью**. Раскладка, которая передаёт только нажатия клавиатуры и движения мыши, не включит режим геймпада.",
        "Запустите игру и нажмите кнопку геймпада. Проверьте, что крестовина переключает пункты меню, а A выбирает пункт.",
    ],
    pc_h="Установка на Windows",
    pc=[
        "Установите [Python 3](https://www.python.org/downloads/). Включите Python Launcher или добавьте Python в PATH, чтобы установщик смог его найти.",
        f"Скачайте [{ZIP}]({RELEASE}), распакуйте архив и закройте игру.",
        "Запустите `install.bat` из распакованной папки и дождитесь сообщения об успешной установке.",
        "Подключите контроллер и используйте раскладку геймпада в Steam Input. Для контроллеров PlayStation настройте передачу ввода геймпада через Steam Input.",
        "Запустите игру и проверьте управление в главном меню. Игровая проверка на Windows была ограниченной; подробности — в разделе «Что проверено и какие есть ограничения».",
    ],
    ctrl_h="Управление", t_btn="Кнопка", t_act="Действие",
    ctrl=[
        ("Крестовина / левый стик", "Выбор карт, ячеек поля и пунктов меню; передвижение по хижине там, где оно доступно"),
        ("A", "Подтвердить выбор, выбрать объект или разыграть карту"),
        ("B", "Отменить действие; вернуться назад в меню Kaycee's Mod"),
        ("X", "Открыть справку о способностях выбранной карты; повторные нажатия переключают доступные значки"),
        ("RT / LT", "Завершить ход и перейти к фазе атаки"),
        ("LB / RB", "Перебрать доступные объекты, в том числе те, до которых не добраться крестовиной"),
        ("Правый стик", "Осмотреться; перелистнуть страницы книги правил"),
        ("Start / Menu", "Открыть меню паузы"),
    ],
    ctrl_notes=[
        "Обозначения кнопок приведены для Xbox и Steam Deck. На контроллерах PlayStation используйте соответствующие кнопки своей раскладки Steam Input.",
        "**Если крестовина не выбирает нужный объект:** переключитесь на него кнопками LB / RB и нажмите A. Это также помогает, когда крестовина используется для передвижения.",
        "При использовании тачпада как мыши игра переключается в режим мыши. Чтобы вернуться к геймпаду, нажмите его кнопку.",
    ],
    tested_h="Что проверено и какие есть ограничения",
    tested=[
        f"Основная проверка автора — **Steam Deck, версия для Linux, сборка {BUILD}**: несколько полных забегов в Kaycee's Mod.",
        "По результатам этой проверки работают главное меню, пауза, меню Kaycee's Mod, выбор и розыгрыш карт, предметы и взаимодействия в хижине, в том числе с часами, тотемами и сейфом.",
        "Отдельные акты сюжета и финал полностью не проверены. На Windows проверяли установку и запуск, но играли мало.",
        "Навигация учитывает расположение объектов на экране. Иногда выбор переходит на неожиданный объект; в таком случае попробуйте LB / RB или тачпад.",
        "Совместимость с другими модами не проверена. Моды, меняющие те же файлы, могут помешать установке или повлиять на управление.",
    ],
    faq_h="Решение проблем",
    faq=[
        ("Установщик не находит игру.", "В Steam откройте **Inscryption → Свойства → Установленные файлы → Обзор**, чтобы найти папку игры. В терминале, открытом в папке патча, укажите этот путь:\n\nSteam Deck:\n\n```sh\nsh install_deck.sh --game \"/путь/к/Inscryption\"\n```\n\nWindows:\n\n```bat\ninstall.bat --game \"C:\\путь\\к\\Inscryption\"\n```\n\nЗамените пример настоящим путём и сохраните кавычки."),
        ("Файлы игры не совпадают с поддерживаемой версией.", f"Причиной может быть другая сборка игры, изменения от другого мода или повреждённая установка. Установщик остановится до применения патча. Сначала проверьте версию и установленные моды. **Проверка целостности файлов** в Steam восстановит изменённые файлы игры и может удалить изменения других модов. Если у вас сборка, отличная от {BUILD}, дождитесь совместимого релиза патча."),
        ("Патч установлен, но кнопки не работают.", "Проверьте, что Steam Input передаёт ввод геймпада. Раскладка клавиатуры и мыши не включит это управление. На Steam Deck также проверьте, что установлена версия игры для Linux. После использования тачпада нажмите кнопку геймпада."),
        ("Установка завершилась ошибкой после частичного применения патча.", "Закройте игру и восстановите файлы командами из раздела «Удаление патча». При обращении на GitHub приложите текст ошибки."),
        ("После обновления или проверки файлов управление пропало.", "Steam мог восстановить оригинальные файлы. Запустите установщик ещё раз: перед применением он проверит совместимость. Если файлы больше не подходят, дождитесь совместимого релиза патча."),
        ("Патч меняет сохранения или достижения?", "Установщик изменяет файлы игры и добавляет библиотеку навигации. Файлы сохранений и данные достижений он не редактирует. Это не гарантирует отсутствие любых ошибок во время игры, поэтому сохраните резервную копию сохранений."),
    ],
    un_h="Удаление патча",
    un_intro="Закройте Inscryption. В терминале, открытом в распакованной папке патча, выполните команду для своей платформы:",
    un_note="Установщик восстановит файлы из копий `*.gamepad_bak`, расположенных рядом с изменёнными файлами игры, и удалит библиотеку навигации. Если при установке вы указывали `--game`, при восстановлении укажите тот же путь. Используйте этот способ до обновления игры: копии относятся к той версии, которую вы патчили.",
    un_steam="Другой способ — **Steam → Inscryption → Свойства → Установленные файлы → Проверить целостность файлов**. Steam восстановит файлы текущей версии игры. Это может убрать и изменения других модов.",
    how_h="Как работает патч и полезные ссылки",
    how=[
        "Патч включает готовую раскладку геймпада в семи файлах ресурсов, изменяет `Assembly-CSharp.dll` и добавляет `InscryptionGamepadNav.dll` для дополнительной навигации.",
        "Оригинальные файлы игры не распространяются. Установщик изменяет вашу установленную копию; его код и исходники навигации доступны на GitHub.",
    ],
    links=[("Скачать патч", RELEASE), ("Исходный код", REPO), ("Сообщить о проблеме", REPO + "/issues")],
    disc="Неофициальный патч сообщества. Не связан с Daniel Mullins Games и Devolver Digital. Используйте на свой риск.",
    field_labels=("НАЗВАНИЕ", "ЯЗЫК", "ОПИСАНИЕ", "КАТЕГОРИИ", "ФАЙЛЫ РАЗДЕЛОВ"),
    categories="Модификации или настройки (Mods or Tweaks); Основы игры (Game Basics)",
)

L["uk"] = dict(
    steam_lang="ukrainian", name="Українська",
    title="Inscryption: керування геймпадом на Steam Deck і ПК",
    short="Патч вмикає вбудоване керування геймпадом і додає навігацію в меню та вибір об'єктів. Встановлення, кнопки й розв'язання проблем на Steam Deck і Windows. Основне тестування — у Kaycee's Mod на Steam Deck.",
    overview_h="Що робить патч",
    intro=[
        "У ПК-версії Inscryption є консольне керування геймпадом, але воно вимкнене. Цей неофіційний патч вмикає його й додає навігацію в меню та вибір об'єктів, для яких підтримки геймпада не було.",
        "Геймпадом можна вибирати й розігрувати карти, переходити між пунктами меню та завершувати хід. Тачпад і далі працює як миша й стане в пригоді, якщо якийсь об'єкт незручно вибирати кнопками.",
    ],
    download=f"**Завантажити:** [{ZIP}]({RELEASE}) зі сторінки GitHub Releases. Потрібен архів релізу, а не архів вихідного коду Source code.",
    before_h="Перед встановленням",
    before=[
        f"Підтримувана версія гри: **збірка Steam {BUILD}**. Перед встановленням патч звіряє файли гри з контрольними сумами цієї збірки.",
        "На Steam Deck потрібна **версія гри для Linux**. Це керівництво не охоплює запуск Windows-версії через Proton.",
        "Закрийте Inscryption перед встановленням або видаленням патча.",
        "Зробіть копію збережень, зокрема `SaveFile.gwsave`. Програма встановлення створює резервні копії змінюваних файлів гри, а не ваших збережень.",
    ],
    deck_h="Встановлення на Steam Deck",
    deck=[
        "Перейдіть у режим робочого столу: **Steam → Живлення → Перейти на робочий стіл**.",
        f"Завантажте [{ZIP}]({RELEASE}) і розпакуйте його, наприклад у теку «Завантаження».",
        "Відкрийте термінал у розпакованій теці: **права кнопка миші → Відкрити термінал тут**. Виконайте:" + DECK_INSTALL,
        "Дочекайтеся повідомлення про успішне встановлення й поверніться в ігровий режим. Якщо з'явилася помилка, дивіться розділ «Розв'язання проблем» нижче.",
        "Відкрийте Inscryption у бібліотеці, далі **значок геймпада → Налаштування контролера**. Виберіть розкладку геймпада й призначте **правому тачпаду керування мишею**. Розкладка, яка передає лише натискання клавіатури та рухи миші, не ввімкне режим геймпада.",
        "Запустіть гру й натисніть кнопку геймпада. Перевірте, що хрестовина перемикає пункти меню, а A вибирає пункт.",
    ],
    pc_h="Встановлення на Windows",
    pc=[
        "Встановіть [Python 3](https://www.python.org/downloads/). Увімкніть Python Launcher або додайте Python до PATH, щоб програма встановлення могла його знайти.",
        f"Завантажте [{ZIP}]({RELEASE}), розпакуйте архів і закрийте гру.",
        "Запустіть `install.bat` із розпакованої теки й дочекайтеся повідомлення про успішне встановлення.",
        "Під'єднайте контролер і використовуйте розкладку геймпада в Steam Input. Для контролерів PlayStation налаштуйте передавання вводу геймпада через Steam Input.",
        "Запустіть гру й перевірте керування в головному меню. Тестування гри на Windows було обмеженим; подробиці — у розділі «Що перевірено та які є обмеження».",
    ],
    ctrl_h="Керування", t_btn="Кнопка", t_act="Дія",
    ctrl=[
        ("Хрестовина / лівий стік", "Вибір карт, комірок поля та пунктів меню; пересування хатиною там, де воно доступне"),
        ("A", "Підтвердити вибір, вибрати об'єкт або розіграти карту"),
        ("B", "Скасувати дію; повернутися назад у меню Kaycee's Mod"),
        ("X", "Відкрити довідку про здібності вибраної карти; повторні натискання перемикають доступні значки"),
        ("RT / LT", "Завершити хід і перейти до фази атаки"),
        ("LB / RB", "Послідовно перебрати доступні об'єкти, зокрема ті, які не вдається вибрати хрестовиною"),
        ("Правий стік", "Озирнутися; перегорнути сторінки книги правил"),
        ("Start / Menu", "Відкрити меню паузи"),
    ],
    ctrl_notes=[
        "Позначення кнопок наведено для Xbox і Steam Deck. На контролерах PlayStation використовуйте відповідні кнопки своєї розкладки Steam Input.",
        "**Якщо хрестовина не вибирає потрібний об'єкт:** перейдіть до нього кнопками LB / RB і натисніть A. Це також допомагає, коли хрестовина використовується для пересування.",
        "Коли ви використовуєте тачпад як мишу, гра переходить у режим миші. Щоб повернутися до геймпада, натисніть його кнопку.",
    ],
    tested_h="Що перевірено та які є обмеження",
    tested=[
        f"Основне тестування автор проводив на **Steam Deck, версія для Linux, збірка {BUILD}**: кілька повних забігів у Kaycee's Mod.",
        "За результатами цього тестування працюють головне меню, пауза, меню Kaycee's Mod, вибір і розігрування карт, предмети та взаємодії в хатині, зокрема з годинником, тотемами й сейфом.",
        "Окремі акти сюжету й фінал повністю не перевірені. На Windows перевіряли встановлення та запуск, але грали мало.",
        "Навігація враховує розташування об'єктів на екрані. Іноді вибір переходить до неочікуваного об'єкта; у такому разі спробуйте LB / RB або тачпад.",
        "Сумісність з іншими модами не перевірена. Моди, які змінюють ті самі файли, можуть завадити встановленню або вплинути на керування.",
    ],
    faq_h="Розв'язання проблем",
    faq=[
        ("Програма встановлення не знаходить гру.", "У Steam відкрийте **Inscryption → Властивості → Встановлені файли → Огляд**, щоб знайти теку гри. У терміналі, відкритому в теці патча, вкажіть цей шлях:\n\nSteam Deck:\n\n```sh\nsh install_deck.sh --game \"/шлях/до/Inscryption\"\n```\n\nWindows:\n\n```bat\ninstall.bat --game \"C:\\шлях\\до\\Inscryption\"\n```\n\nЗамініть приклад справжнім шляхом і залиште лапки."),
        ("Файли гри не збігаються з підтримуваною версією.", f"Причиною може бути інша збірка гри, зміни від іншого мода або пошкоджене встановлення. Програма зупиниться до застосування патча. Спочатку перевірте версію та встановлені моди. **Перевірка цілісності файлів** у Steam відновить змінені файли гри й може видалити зміни інших модів. Якщо ваша збірка відрізняється від {BUILD}, дочекайтеся сумісного релізу патча."),
        ("Патч встановлено, але кнопки не працюють.", "Перевірте, що Steam Input передає ввід геймпада. Розкладка клавіатури й миші не ввімкне це керування. На Steam Deck також перевірте, що встановлена версія гри для Linux. Після використання тачпада натисніть кнопку геймпада."),
        ("Встановлення завершилося помилкою після часткового застосування патча.", "Закрийте гру й відновіть файли командами з розділу «Видалення патча». Коли повідомлятимете про проблему на GitHub, додайте текст помилки."),
        ("Після оновлення або перевірки файлів керування зникло.", "Steam міг відновити оригінальні файли. Запустіть програму встановлення ще раз: перед застосуванням вона перевірить сумісність. Якщо файли більше не підходять, дочекайтеся сумісного релізу патча."),
        ("Патч змінює збереження чи досягнення?", "Програма встановлення змінює файли гри й додає бібліотеку навігації. Файли збережень і дані досягнень вона не редагує. Це не гарантує відсутності будь-яких помилок під час гри, тому залиште резервну копію збережень."),
    ],
    un_h="Видалення патча",
    un_intro="Закрийте Inscryption. У терміналі, відкритому в розпакованій теці патча, виконайте команду для своєї платформи:",
    un_note="Програма відновить файли з копій `*.gamepad_bak`, розташованих поруч зі зміненими файлами гри, і видалить бібліотеку навігації. Якщо під час встановлення ви вказували `--game`, під час відновлення вкажіть той самий шлях. Скористайтеся цим способом до оновлення гри: копії належать до тієї версії, яку ви змінювали патчем.",
    un_steam="Інший спосіб — **Steam → Inscryption → Властивості → Встановлені файли → Перевірити цілісність файлів**. Steam відновить файли поточної версії гри. Це може прибрати й зміни інших модів.",
    how_h="Як працює патч і корисні посилання",
    how=[
        "Патч вмикає готову розкладку геймпада в семи файлах ресурсів, змінює `Assembly-CSharp.dll` і додає `InscryptionGamepadNav.dll` для додаткової навігації.",
        "Оригінальні файли гри не поширюються. Програма встановлення змінює вашу встановлену копію; її код і вихідний код навігації доступні на GitHub.",
    ],
    links=[("Завантажити патч", RELEASE), ("Вихідний код", REPO), ("Повідомити про проблему", REPO + "/issues")],
    disc="Неофіційний патч спільноти. Не пов'язаний із Daniel Mullins Games та Devolver Digital. Використовуйте на власний ризик.",
    field_labels=("НАЗВА", "МОВА", "ОПИС", "КАТЕГОРІЇ", "ФАЙЛИ РОЗДІЛІВ"),
    categories="Модифікації або налаштування (Mods or Tweaks); Основи гри (Game Basics)",
)


def inline_bb(text):
    """Convert only the Markdown constructs used in our own translations."""
    text = re.sub(r"```(?:sh|bat)\n(.*?)\n```", r"[code]\1[/code]", text, flags=re.S)
    text = re.sub(r"\[([^\]]+)\]\((https://[^)]+)\)", r"[url=\2]\1[/url]", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"[b]\1[/b]", text)
    return re.sub(r"`([^`]+)`", r"[b]\1[/b]", text)


def render_list(items, ordered, steam):
    if steam:
        tag = "olist" if ordered else "list"
        return f"[{tag}]\n" + "\n".join("[*] " + inline_bb(x) for x in items) + f"\n[/{tag}]"
    lines = []
    for i, item in enumerate(items, 1):
        prefix = f"{i}. " if ordered else "- "
        first, *rest = item.splitlines()
        lines.append(prefix + first)
        lines.extend(" " * len(prefix) + line if line else "" for line in rest)
    return "\n".join(lines)


def sections(t, steam=False):
    """Keep native Steam sections and the complete Markdown guide in sync."""
    fmt = inline_bb if steam else lambda x: x
    ul = lambda items: render_list(items, False, steam)
    ol = lambda items: render_list(items, True, steam)
    if steam:
        controls = "[table]\n" + f"[tr][th]{t['t_btn']}[/th][th]{t['t_act']}[/th][/tr]\n"
        controls += "\n".join(f"[tr][td][b]{a}[/b][/td][td]{b}[/td][/tr]" for a, b in t["ctrl"])
        controls += "\n[/table]"
    else:
        controls = f"| {t['t_btn']} | {t['t_act']} |\n|---|---|\n"
        controls += "\n".join(f"| **{a}** | {b} |" for a, b in t["ctrl"])
    troubleshooting = []
    for question, answer in t["faq"]:
        heading = f"[h2]{question}[/h2]" if steam else f"### {question}"
        troubleshooting.append(heading + "\n\n" + fmt(answer))
    disclaimer = f"[i]{t['disc']}[/i]" if steam else f"*{t['disc']}*"
    return [
        ("overview", t["overview_h"], "\n\n".join(fmt(p) for p in t["intro"] + [t["download"]])),
        ("before", t["before_h"], ul(t["before"])),
        ("deck", t["deck_h"], ol(t["deck"])),
        ("windows", t["pc_h"], ol(t["pc"])),
        ("controls", t["ctrl_h"], controls + "\n\n" + "\n\n".join(fmt(p) for p in t["ctrl_notes"])),
        ("coverage", t["tested_h"], ul(t["tested"])),
        ("troubleshooting", t["faq_h"], "\n\n".join(troubleshooting)),
        ("remove", t["un_h"], "\n\n".join(fmt(p) for p in [t["un_intro"], "**Steam Deck:**", DECK_RESTORE, "**Windows:**", PC_RESTORE, t["un_note"], t["un_steam"]])),
        ("links", t["how_h"], "\n\n".join(fmt(p) for p in t["how"]) + "\n\n" + ul([f"[{label}]({url})" for label, url in t["links"]]) + "\n\n" + disclaimer),
    ]


def md(t):
    return "# " + t["title"] + "\n\n" + "\n\n".join("## " + title + "\n\n" + body for _, title, body in sections(t)) + "\n"


def bb(t):
    return "\n\n".join(f"[h1]{title}[/h1]\n\n{body}" for _, title, body in sections(t, steam=True)) + "\n"


def generate():
    root = Path(__file__).resolve().parent.parent
    for code, t in L.items():
        (root / "docs" / f"GUIDE_{code}.md").write_text(md(t), encoding="utf-8")
        (root / "steam" / f"STEAM_{code}.txt").write_text(bb(t), encoding="utf-8")
        folder = root / "steam" / "sections" / code
        folder.mkdir(parents=True, exist_ok=True)
        index = []
        for number, (key, title, body) in enumerate(sections(t, steam=True), 1):
            filename = f"{number:02}_{key}.txt"
            (folder / filename).write_text(body + "\n", encoding="utf-8")
            index.append(dict(title=title, file=filename))
        (folder / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        title_label, language_label, desc_label, category_label, section_label = t["field_labels"]
        fields = (f"{title_label}:\n{t['title']}\n\n{language_label}: {t['name']} ({t['steam_lang']})\n\n"
                  f"{desc_label}:\n{t['short']}\n\n{category_label}:\n{t['categories']}\n\n"
                  f"{section_label}: sections/{code}/index.json\n")
        (root / "steam" / f"STEAM_{code}_fields.txt").write_text(fields, encoding="utf-8")
        print("ok", code)


if __name__ == "__main__":
    generate()
