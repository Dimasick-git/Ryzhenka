<div align="center">

<a href="https://dimasick-git.github.io/Ryzhenka/">
  <img src="./assets/Ryazhalogo.png" alt="Ryazhenka CFW" width="100%">
</a>

# Ryazhenka CFW

[![Latest release](https://img.shields.io/github/v/release/Dimasick-git/Ryzhenka?style=for-the-badge&logo=github&logoColor=white&label=Latest%20release)](https://github.com/Dimasick-git/Ryzhenka/releases/latest)
[![Ryazhenka downloads](https://img.shields.io/github/downloads/Dimasick-git/Ryzhenka/total?style=for-the-badge&label=Ryazhenka%20downloads)](https://github.com/Dimasick-git/Ryzhenka/releases)
[![Website](https://img.shields.io/badge/Website-Open-2ea44f?style=for-the-badge&logo=googlechrome&logoColor=white)](https://dimasick-git.github.io/Ryzhenka/)
[![Telegram](https://img.shields.io/badge/Telegram-Community-2CA5E0?style=for-the-badge&logo=telegram&logoColor=white)](https://t.me/Ryazhenkacfw)
[![License](https://img.shields.io/badge/License-MIT-black?style=for-the-badge)](LICENCE)

</div>

## English — short overview

Ryazhenka is a Nintendo Switch custom-firmware ecosystem built around Atmosphere and Hekate. It combines the main CFW distribution with overlays, performance tools, monitoring, utilities, and related Switch projects. Download the latest package from [Releases](https://github.com/Dimasick-git/Ryzhenka/releases/latest), read the [installation guide](docs/INSTALL.md), or open the [project website](https://dimasick-git.github.io/Ryzhenka/).

> The aggregate counter below is updated automatically from release assets across all repositories listed in [`scripts/repos.txt`](scripts/repos.txt).

---

# Ryazhenka — подробная информация

## Что это за проект

**Ryazhenka** — это экосистема кастомной прошивки Nintendo Switch на базе **Atmosphere** и **Hekate**. Основной репозиторий содержит сборку Ryazhenka и ссылки на связанные проекты: оверлеи, мониторинг, управление частотами, системные утилиты и дополнительные инструменты.

Содержимое сборки, совместимость компонентов и порядок обновления зависят от конкретного релиза. Поэтому перед установкой или обновлением нужно открыть release notes и использовать файлы только из официальных страниц проекта.

## Быстрые ссылки

Текущий релиз: [Ряженка 8.1.0](https://github.com/Dimasick-git/Ryzhenka/releases/tag/v8.1.0), Atmosphère 1.12.0 / HOS 23.0.1. Состав и изменения: [описание релиза](docs/releases/v8.1.0.md).

| Раздел | Ссылка |
|---|---|
| Последний релиз | [Скачать Ryazhenka](https://github.com/Dimasick-git/Ryzhenka/releases/latest) |
| Все релизы | [Открыть releases](https://github.com/Dimasick-git/Ryzhenka/releases) |
| Сайт проекта | [dimasick-git.github.io/Ryzhenka](https://dimasick-git.github.io/Ryzhenka/) |
| Установка | [docs/INSTALL.md](docs/INSTALL.md) |
| Частые вопросы | [docs/FAQ.md](docs/FAQ.md) |
| Разработка и CI | [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md) |
| Участие в проекте | [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md) |
| Сообщество | [Telegram](https://t.me/Ryazhenkacfw) |

## Статистика экосистемы

| Показатель | Значение |
|---|---:|
| **Скачивания всех отслеживаемых release assets** | **<!--TOTAL_DOWNLOADS-->**27775**<!--/TOTAL_DOWNLOADS-->** |
| Репозитории в автоматическом подсчёте | **18** |
| Основной репозиторий | [Dimasick-git/Ryzhenka](https://github.com/Dimasick-git/Ryzhenka) |
| Последний основной релиз | [Открыть последний релиз](https://github.com/Dimasick-git/Ryzhenka/releases/latest) |

### Как считается количество скачиваний

Скрипт [`scripts/update_downloads.py`](scripts/update_downloads.py) получает список из [`scripts/repos.txt`](scripts/repos.txt), проходит по всем доступным страницам релизов каждого репозитория и суммирует `download_count` всех release assets. Workflow запускается по расписанию, вручную и после публикации нового релиза. Поэтому число выше относится ко всей отслеживаемой экосистеме, а не только к архивам главного репозитория.

## Установка

Перед началом сделайте резервную копию важных данных консоли и внимательно проверьте модель Nintendo Switch. Кастомная прошивка и модификация системных файлов выполняются на ваш риск.

1. Откройте [последний релиз Ryazhenka](https://github.com/Dimasick-git/Ryzhenka/releases/latest) и прочитайте его описание.
2. Скачайте нужный архив и распакуйте его содержимое в корень SD-карты, отформатированной в FAT32.
3. Для непатченной V1 используйте RCM и Hekate.
4. Для patched V1, V2, Lite и OLED необходим совместимый модчип.
5. Запустите конфигурацию Atmosphere из релиза через Hekate.
6. После запуска проверьте совместимость Atmosphere, HOS и установленных модулей.

Полная пошаговая инструкция находится в [docs/INSTALL.md](docs/INSTALL.md). Таблица совместимости и ответы на типовые вопросы находятся в [docs/FAQ.md](docs/FAQ.md).

## Состав экосистемы

<!-- Таблица генерируется: scripts/ecosystem.json -> python3 scripts/ecosystem.py update-readme. Руками не править. -->
<!--ECOSYSTEM-->
### CFW и загрузчик

| Проект | Назначение | Репозиторий |
|---|---|---|
| **Ryazhenka** | Основная сборка CFW, сайт и релизы; здесь же реестр и счётчик загрузок всей экосистемы | [Ryzhenka](https://github.com/Dimasick-git/Ryzhenka) |
| **Atmosphere-RYZ** | Ryazhenka 8.1.0 на Atmosphère 1.12.0 (HOS 23.0.0): свой сплэш и строка версии | [Atmosphere-RYZ](https://github.com/Dimasick-git/Atmosphere-RYZ) |
| **hekate** | Форк загрузчика hekate с автоснятием ключей и exosphere с карты; основа Metis | [Hekate](https://github.com/Dimasick-git/Hekate) |
| **Metis** | hekate/Nyx с подбором вольтажей ЦПУ до загрузки HOS; результат забирает Ryazha-clk | закрытый |

### Частоты и производительность

| Проект | Назначение | Репозиторий |
|---|---|---|
| **Ryazha-clk** | Разгон и андервольт ЦПУ, ГПУ и ОЗУ (Марико и Эриста): релизы, руководство и заметки к выпускам | [Sys-clk](https://github.com/Dimasick-git/Sys-clk) |
| **Ryazha-clk (исходник)** | Кип-лоадер, демон и оверлей Ryazha-clk; выпуски — в Sys-clk | закрытый |
| **FSR-NX** | Ядро SaltyNX с AMD FSR 1, генерацией кадров и родным рендером игр; ручки — в оверлее Ryazha-clk | закрытый |

### Оверлеи и библиотека

| Проект | Назначение | Репозиторий |
|---|---|---|
| **Ryzhand Overlay** | Меню Ryzhand: запуск оверлеев, пакеты, темы и настройки, размытие на видеочипе (deko3d) | [Ryazhahand-Overlay](https://github.com/Dimasick-git/Ryazhahand-Overlay) |
| **libryazhahand-deko** | Библиотека оверлеев: libtesla, libryazha и libglass — живое стекло под меню (deko3d) | [libryazhahand-deko](https://github.com/Dimasick-git/libryazhahand-deko) |
| **nx-ovlloader** | Загрузчик оверлеев: стартует с консолью и по комбо поднимает меню Ryzhand | [nx-ovlloader](https://github.com/Dimasick-git/nx-ovlloader) |
| **sys-quick** | Замена системного быстрого меню (overlayDisp) в стиле Ryzhand | закрытый |
| **Ryazha Status Monitor** | Частоты, нагрузка, температуры и FPS: полный режим, Mini, Micro и график FPS | [Ryazha-Status-Monitor](https://github.com/Dimasick-git/Ryazha-Status-Monitor) |
| **FPSLocker** | Ограничение FPS и патчи частоты кадров в играх (плагин SaltyNX) | [FPSLocker](https://github.com/Dimasick-git/FPSLocker) |
| **Fizeau** | Цветокоррекция экрана: модуль и оверлей настроек | [Fizeau](https://github.com/Dimasick-git/Fizeau) |
| **EdiZon** | Читы Atmosphère, температуры, частоты и сеть | [EdiZon](https://github.com/Dimasick-git/EdiZon) |
| **ovlSysmodules** | Список установленных модулей: включить, выключить, запустить | [ovlSysmodules](https://github.com/Dimasick-git/ovlSysmodules) |
| **ReverseNX-RT** | Режим портатив/док и разрешение игры на лету (через SaltyNX) | [ReverseNX-RT](https://github.com/Dimasick-git/ReverseNX-RT) |
| **RyazhTune** | Фоновая музыка в играх и меню: модуль sys-tune и оверлей управления | [RyazhaTune](https://github.com/Dimasick-git/RyazhaTune) |

### Системные модули

| Проект | Назначение | Репозиторий |
|---|---|---|
| **Mission Control** | Bluetooth-контроллеры других консолей; сон в режиме полёта | [Mission-Control](https://github.com/Dimasick-git/Mission-Control) |
| **Switch Lite Rumble** | Вибрация игр на Switch Lite: HD Rumble тоном 225 Гц через динамики консоли | [Switch-lite-Rumble](https://github.com/Dimasick-git/Switch-lite-Rumble) |

### Приложения

| Проект | Назначение | Репозиторий |
|---|---|---|
| **SwitchWave** | Аппаратный медиаплеер на mpv и FFmpeg с русской локализацией | [SwitchWave](https://github.com/Dimasick-git/SwitchWave) |
| **PPSSPP** | Эмулятор PSP, пересобранный под HOS 21 | [PPSSPP](https://github.com/Dimasick-git/PPSSPP) |
| **Minecraft Shader Studio** | Сборка и проверка шейдеров Minecraft (Vulkan material.bin) для Switch | [Minecraft-Shader-Studio-for-Switch](https://github.com/Dimasick-git/Minecraft-Shader-Studio-for-Switch) |

### Порты игр

| Проект | Назначение | Репозиторий |
|---|---|---|
| **ULTRAKILL NX** | Неофициальный порт ULTRAKILL: гироскоп, FSR1, звук и видео | [ULTRAKILL-NX](https://github.com/Dimasick-git/ULTRAKILL-NX) |
| **Lucid Blocks NX** | Неофициальный порт Lucid Blocks (Godot) | [LUCID-BLOCKS-NX](https://github.com/Dimasick-git/LUCID-BLOCKS-NX) |
| **Vintage Story NX** | Опытный слой совместимости Vintage Story для Switch | закрытый |
| **Vintage Story Android** | Неофициальный порт Vintage Story на Android ARM64 | [Vintage-Story-Android](https://github.com/Dimasick-git/Vintage-Story-Android) |

### Утилиты и сообщество

| Проект | Назначение | Репозиторий |
|---|---|---|
| **Ryazhenka Updater** | Обновление пакета Ряженки прямо на консоли (русский AIO Switch Updater) | [AIO-Switch-Updater](https://github.com/Dimasick-git/AIO-Switch-Updater) |
| **Ryazhenkabestcfw Tuner** | Пакет настроек и обслуживания для Atmosphère и меню Ryzhand | [Ryazhenkabestcfw-Tuner](https://github.com/Dimasick-git/Ryazhenkabestcfw-Tuner) |
| **Ryazhenka-resore** | Зеркало ресурсов Ultra-NX/Ultra-Resources для тюнера, синк каждые 6 ч | [Ryazhenka-resore](https://github.com/Dimasick-git/Ryazhenka-resore) |
| **RyazhaAI** | Ассистент по CFW и homebrew на 12+ AI API | [RyazhaAI](https://github.com/Dimasick-git/RyazhaAI) |
| **Ryazhenka Bot** | Telegram-бот сообщества: поиск гайдов, автосинк YouTube и GitHub | [Ryazhenka_Bot](https://github.com/Dimasick-git/Ryazhenka_Bot) |
| **Ryazha-cheker** | Монитор репозиториев: коммиты, релизы, PR и прогоны — в Telegram | [Ryazha-cheker](https://github.com/Dimasick-git/Ryazha-cheker) |
| **Ryazha Repo Monitor** | Отчёт по проектам: релизы и скачивания каждые 6 ч | закрытый |

### Исследования

| Проект | Назначение | Репозиторий |
|---|---|---|
| **OLED refresh rate** | Что держит панель OLED выше ~64 Гц: замеры DSI | [switch-oled-refresh-rate](https://github.com/Dimasick-git/switch-oled-refresh-rate) |
| **OLED panel lvl3** | Снятие третьего уровня защиты регистров панели OLED (AMS699VC01) и карта её команд | [switch-oled-panel-lvl3](https://github.com/Dimasick-git/switch-oled-panel-lvl3) |
| **TRM library** | Технические руководства Tegra X1 и Switch | закрытый |
| **qlaunch-ext-lab** | Опытная открытая реализация меню HOME (qlaunch) | закрытый |
<!--/ECOSYSTEM-->

Полный технический список репозиториев, используемый счётчиком загрузок, находится в [`scripts/repos.txt`](scripts/repos.txt).

## Документация

| Документ | Описание |
|---|---|
| [INSTALL.md](docs/INSTALL.md) | Установка, подготовка SD-карты и запуск |
| [FAQ.md](docs/FAQ.md) | Совместимость, безопасность и частые вопросы |
| [DEVELOPMENT.md](docs/DEVELOPMENT.md) | Локальная разработка, сборка и автоматизации |
| [CONTRIBUTING.md](docs/CONTRIBUTING.md) | Правила предложений, issues и pull requests |
| [README-DEPLOY.md](README-DEPLOY.md) | Диагностика и описание деплоя GitHub Pages |

## Обновления и помощь

Новости, новые сборки и файлы публикуются через [GitHub Releases](https://github.com/Dimasick-git/Ryzhenka/releases). Если вы нашли ошибку, создайте [Issue](https://github.com/Dimasick-git/Ryzhenka/issues) с описанием модели консоли, версии релиза и шагов воспроизведения. Для быстрых вопросов доступен [Telegram](https://t.me/Ryazhenkacfw).

## Лицензия

Проект распространяется по лицензии [MIT](LICENCE). Перед использованием сторонних компонентов проверьте их собственные лицензии и условия распространения.
