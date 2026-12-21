<div align="center">

<a href="https://dimasick-git.github.io/Ryzhenka/">
  <img src="./assets/Ryazhalogo.png" alt="Ryazhenka" width="112">
</a>

<h1>Ryazhenka</h1>

<p><strong>Экосистема CFW и homebrew-инструментов для Nintendo Switch</strong></p>

<p>Atmosphère, hekate, управление производительностью, оверлеи и системные утилиты.</p>

[![Последний релиз](https://img.shields.io/github/v/release/Dimasick-git/Ryzhenka?style=flat-square&label=release&color=c55a2b)](https://github.com/Dimasick-git/Ryzhenka/releases/latest)
[![Загрузки](https://img.shields.io/github/downloads/Dimasick-git/Ryzhenka/total?style=flat-square&label=downloads&color=3e6b48)](https://github.com/Dimasick-git/Ryzhenka/releases)
[![Сайт](https://img.shields.io/badge/site-open-c55a2b?style=flat-square)](https://dimasick-git.github.io/Ryzhenka/)
[![Telegram](https://img.shields.io/badge/Telegram-community-2CA5E0?style=flat-square&logo=telegram&logoColor=white)](https://t.me/Ryazhenkacfw)
[![Лицензия MIT](https://img.shields.io/badge/license-MIT-black?style=flat-square)](LICENCE)

[Скачать релиз](https://github.com/Dimasick-git/Ryzhenka/releases/latest) ·
[Установка](docs/INSTALL.md) ·
[Экосистема](#экосистема) ·
[FAQ](docs/FAQ.md) ·
[Документация](#документация)

</div>

---

## Исправления для v8.1.5

[Полная сборка Ryazhenkabestcfw.zip](https://github.com/Dimasick-git/Ryzhenka/releases/download/v8.1.5/Ryazhenkabestcfw.zip) уже содержит все исправления. Распакуйте её в корень microSD и перезагрузите консоль.

- **[Ryazhenka Updater 1.25.2](https://github.com/Dimasick-git/Ryzhenka/releases/download/v8.1.5/Ryazhenka_AIO.zip)** сохраняет настроенный загрузчик Ryazha-clk при повторной установке той же сборки. Перед обновлением через AIO распакуйте отдельный архив приложения в корень microSD и запустите версию 1.25.2. При смене самого загрузчика по-прежнему возможна дополнительная перезагрузка.
- **[Ryazha Status Monitor 1.5.7](https://github.com/Dimasick-git/Ryazha-Status-Monitor/releases/tag/1.5.7-sys-quick)** берёт время и часовой пояс из системы Switch в режимах Mini и Micro. После установки заново откройте монитор.
- **RyazhaHome 1.1.9 и [Ryzhand Overlay 2.6.1](https://github.com/Dimasick-git/Ryazhahand-Overlay/releases/tag/v2.6.1)** используют системное время и часовой пояс. Для фоновой синхронизации по NTP включите синхронизацию через интернет в разделе «Система → Дата и время». В ручном режиме HOME не меняет время. Проверка на консоли пока не завершена.
- **RyazhaHome** быстрее показывает экран блокировки. Сначала загружается последняя игра, затем остальные обложки по очереди. Исправлен вылет при загрузке новой обложки после удаления игры с временной иконкой.
- **Экран блокировки** больше не принимает отклонения и нажатия стиков за команды разблокировки.
- **Wi-Fi и DNS** сохраняют ручные настройки и возврат к автоматическому DNS. HOME находит активный профиль и за пределами первых 16 сохранённых сетей.
- **Ryazha-Quick 2.6.0** получила недостающий загрузчик E51C для запуска оверлеев из панели. Удерживайте HOME и выберите нужную плитку.
- **Ryazha-clk 3.7.1** продолжает регулировать CPU, когда система ограничивает только GPU. При длительной работе ниже цели с тем же пределом напряжения повторные запросы частоты отправляются реже. Ваши настройки напряжения остаются прежними.

## Обзор

Ryazhenka — готовая сборка CFW для Nintendo Switch и связанный с ней набор публичных проектов. Основной релиз объединяет Atmosphère-RYZ и hekate с конфигурацией сборки; экосистема расширяет её инструментами производительности, оверлеями, системными модулями, приложениями и исследовательскими проектами.

| Подсистема | Назначение | Основные проекты |
|---|---|---|
| Загрузка и CFW | Запуск системы и базовая конфигурация | [Atmosphere-RYZ](https://github.com/Dimasick-git/Atmosphere-RYZ), [hekate](https://github.com/Dimasick-git/Hekate) |
| Производительность | Настройка частот и наблюдение за состоянием системы | [Ryazha-clk](https://github.com/Dimasick-git/Sys-clk), [Ryazha Status Monitor](https://github.com/Dimasick-git/Ryazha-Status-Monitor) |
| Интерфейс и оверлеи | Управление компонентами и расширениями | [Ryzhand Overlay](https://github.com/Dimasick-git/Ryazhahand-Overlay), [libryazhahand-deko](https://github.com/Dimasick-git/libryazhahand-deko) |
| Обновление и настройка | Обновление сборки и пользовательские настройки | [Ryazhenka Updater](https://github.com/Dimasick-git/AIO-Switch-Updater), [Ryazhenkabestcfw Tuner](https://github.com/Dimasick-git/Ryazhenkabestcfw-Tuner) |

> Каталог ниже описывает публичные репозитории экосистемы, а не гарантированный состав каждого архива сборки. Состав, совместимые версии Atmosphère и HOS и известные ограничения проверяйте в заметках к конкретному [релизу](https://github.com/Dimasick-git/Ryzhenka/releases).

## Установка

> [!WARNING]
> Модификация консоли и установка CFW выполняются на ваш риск. До начала работ сделайте резервную копию NAND и ключей, проверьте модель консоли и внимательно прочитайте руководство.

1. Откройте [страницу последнего релиза](https://github.com/Dimasick-git/Ryzhenka/releases/latest) и сверьте заметки к выпуску с версией HOS.
2. Распакуйте архив в корень SD-карты, отформатированной в FAT32.
3. Для непатченной Switch V1 используйте RCM. Для патченной V1, V2, Lite и OLED нужен совместимый модчип.
4. Загрузите конфигурацию Atmosphère через hekate и проверьте, что требуемые модули и оверлеи установлены.

Подробная процедура, требования к карте и варианты первого запуска описаны в [руководстве по установке](docs/INSTALL.md). Вопросы совместимости и устранения неполадок собраны в [FAQ](docs/FAQ.md).

> [!NOTE]
> Свежие сборки оверлеев собираются каждую ночь из `main` их репозиториев и выкладываются в предрелиз
> [`nightly`](https://github.com/Dimasick-git/Ryzhenka/releases/tag/nightly). На консоли они не проверяются;
> для обычной установки используйте последний релиз.

## Экосистема

Публичные проекты сгруппированы по назначению. Таблица, карта состава и граф зависимостей генерируются из [`scripts/ecosystem.json`](scripts/ecosystem.json); данные о версиях и последнем обновлении берутся из GitHub.

<a id="-экосистема"></a>

<!-- Генерируется: scripts/ecosystem.json -> python3 scripts/ecosystem.py update-readme. Руками не править. -->
<!--ECOSYSTEM-MAP-->

```mermaid
mindmap
  root((Ryazhenka))
    CFW и загрузчик
      Atmosphere-RYZ
      hekate
    Частоты и производительность
      Ryazha-clk
    Оверлеи и библиотека
      Ryzhand Overlay
      libryazhahand-deko
      nx-ovlloader
      Ryazha Status Monitor
      FPSLocker
      Fizeau
      EdiZon
      ovlSysmodules
      ReverseNX-RT
      RyazhTune
    Системные модули
      Mission Control
      Switch Lite Rumble
    Приложения
      SwitchWave
      PPSSPP
      Minecraft Shader Studio
    Порты игр
      ULTRAKILL NX
      Lucid Blocks NX
      Vintage Story Android
    Утилиты и сообщество
      Ryazhenka Updater
      Ryazhenkabestcfw Tuner
      Ryazhenka-resore
      RyazhaAI
      Ryazhenka Bot
      Ryazha-cheker
    Исследования
      OLED refresh rate
      OLED panel lvl3
```

<!--/ECOSYSTEM-MAP-->

<!--ECOSYSTEM-->

### CFW и загрузчик

| Проект | Что это | Версия |
|---|---|:-:|
| [**Ryazhenka**](https://github.com/Dimasick-git/Ryzhenka) | Основная сборка CFW, сайт и релизы; здесь же реестр и карта всей экосистемы | [![релиз](https://img.shields.io/github/v/release/Dimasick-git/Ryzhenka?style=flat-square&label=&color=c55a2b)](https://github.com/Dimasick-git/Ryzhenka/releases) |
| [**Atmosphere-RYZ**](https://github.com/Dimasick-git/Atmosphere-RYZ) | Atmosphère в версии Ряженки: свой сплэш, строка версии и настройки сборки | [![релиз](https://img.shields.io/github/v/release/Dimasick-git/Atmosphere-RYZ?style=flat-square&label=&color=c55a2b)](https://github.com/Dimasick-git/Atmosphere-RYZ/releases) |
| [**hekate**](https://github.com/Dimasick-git/Hekate) | Форк загрузчика hekate: автоснятие ключей и exosphere с карты | [![релиз](https://img.shields.io/github/v/release/Dimasick-git/Hekate?style=flat-square&label=&color=c55a2b)](https://github.com/Dimasick-git/Hekate/releases) |

### Частоты и производительность

| Проект | Что это | Версия |
|---|---|:-:|
| [**Ryazha-clk**](https://github.com/Dimasick-git/Sys-clk) | Разгон и андервольт ЦПУ, ГПУ и ОЗУ (Марико и Эриста): релизы, руководство и заметки к выпускам | [![релиз](https://img.shields.io/github/v/release/Dimasick-git/Sys-clk?style=flat-square&label=&color=c55a2b)](https://github.com/Dimasick-git/Sys-clk/releases) |

### Оверлеи и библиотека

| Проект | Что это | Версия |
|---|---|:-:|
| [**Ryzhand Overlay**](https://github.com/Dimasick-git/Ryazhahand-Overlay) | Меню Ryzhand: запуск оверлеев, пакеты, темы и настройки, размытие на видеочипе (deko3d) | [![релиз](https://img.shields.io/github/v/release/Dimasick-git/Ryazhahand-Overlay?style=flat-square&label=&color=c55a2b)](https://github.com/Dimasick-git/Ryazhahand-Overlay/releases) |
| [**libryazhahand-deko**](https://github.com/Dimasick-git/libryazhahand-deko) | Библиотека оверлеев: libtesla, libryazha и libglass — живое стекло под меню (deko3d) | [![обновлён](https://img.shields.io/github/last-commit/Dimasick-git/libryazhahand-deko?style=flat-square&label=&color=3e6b48)](https://github.com/Dimasick-git/libryazhahand-deko/commits) |
| [**nx-ovlloader**](https://github.com/Dimasick-git/nx-ovlloader) | Загрузчик оверлеев: стартует с консолью и по комбо поднимает меню Ryzhand | [![обновлён](https://img.shields.io/github/last-commit/Dimasick-git/nx-ovlloader?style=flat-square&label=&color=3e6b48)](https://github.com/Dimasick-git/nx-ovlloader/commits) |
| [**Ryazha Status Monitor**](https://github.com/Dimasick-git/Ryazha-Status-Monitor) | Частоты, нагрузка, температуры и FPS: полный режим, Mini, Micro и график FPS | [![релиз](https://img.shields.io/github/v/release/Dimasick-git/Ryazha-Status-Monitor?style=flat-square&label=&color=c55a2b)](https://github.com/Dimasick-git/Ryazha-Status-Monitor/releases) |
| [**FPSLocker**](https://github.com/Dimasick-git/FPSLocker) | Ограничение FPS и патчи частоты кадров в играх (плагин SaltyNX) | [![релиз](https://img.shields.io/github/v/release/Dimasick-git/FPSLocker?style=flat-square&label=&color=c55a2b)](https://github.com/Dimasick-git/FPSLocker/releases) |
| [**Fizeau**](https://github.com/Dimasick-git/Fizeau) | Цветокоррекция экрана: модуль и оверлей настроек | [![релиз](https://img.shields.io/github/v/release/Dimasick-git/Fizeau?style=flat-square&label=&color=c55a2b)](https://github.com/Dimasick-git/Fizeau/releases) |
| [**EdiZon**](https://github.com/Dimasick-git/EdiZon) | Читы Atmosphère, температуры, частоты и сеть | [![релиз](https://img.shields.io/github/v/release/Dimasick-git/EdiZon?style=flat-square&label=&color=c55a2b)](https://github.com/Dimasick-git/EdiZon/releases) |
| [**ovlSysmodules**](https://github.com/Dimasick-git/ovlSysmodules) | Список установленных модулей: включить, выключить, запустить | [![релиз](https://img.shields.io/github/v/release/Dimasick-git/ovlSysmodules?style=flat-square&label=&color=c55a2b)](https://github.com/Dimasick-git/ovlSysmodules/releases) |
| [**ReverseNX-RT**](https://github.com/Dimasick-git/ReverseNX-RT) | Режим портатив/док и разрешение игры на лету (через SaltyNX) | [![релиз](https://img.shields.io/github/v/release/Dimasick-git/ReverseNX-RT?style=flat-square&label=&color=c55a2b)](https://github.com/Dimasick-git/ReverseNX-RT/releases) |
| [**RyazhTune**](https://github.com/Dimasick-git/RyazhaTune) | Фоновая музыка в играх и меню: модуль sys-tune и оверлей управления | [![релиз](https://img.shields.io/github/v/release/Dimasick-git/RyazhaTune?style=flat-square&label=&color=c55a2b)](https://github.com/Dimasick-git/RyazhaTune/releases) |

### Системные модули

| Проект | Что это | Версия |
|---|---|:-:|
| [**Mission Control**](https://github.com/Dimasick-git/Mission-Control) | Bluetooth-контроллеры других консолей; сон в режиме полёта | [![релиз](https://img.shields.io/github/v/release/Dimasick-git/Mission-Control?style=flat-square&label=&color=c55a2b)](https://github.com/Dimasick-git/Mission-Control/releases) |
| [**Switch Lite Rumble**](https://github.com/Dimasick-git/Switch-lite-Rumble) | Вибрация игр на Switch Lite: HD Rumble тоном 225 Гц через динамики консоли | [![релиз](https://img.shields.io/github/v/release/Dimasick-git/Switch-lite-Rumble?include_prereleases&style=flat-square&label=&color=c55a2b)](https://github.com/Dimasick-git/Switch-lite-Rumble/releases) |

### Приложения

| Проект | Что это | Версия |
|---|---|:-:|
| [**SwitchWave**](https://github.com/Dimasick-git/SwitchWave) | Аппаратный медиаплеер на mpv и FFmpeg с русской локализацией | [![релиз](https://img.shields.io/github/v/release/Dimasick-git/SwitchWave?style=flat-square&label=&color=c55a2b)](https://github.com/Dimasick-git/SwitchWave/releases) |
| [**PPSSPP**](https://github.com/Dimasick-git/PPSSPP) | Эмулятор PSP, пересобранный под свежие версии HOS | [![релиз](https://img.shields.io/github/v/release/Dimasick-git/PPSSPP?style=flat-square&label=&color=c55a2b)](https://github.com/Dimasick-git/PPSSPP/releases) |
| [**Minecraft Shader Studio**](https://github.com/Dimasick-git/Minecraft-Shader-Studio-for-Switch) | Сборка и проверка шейдеров Minecraft (Vulkan material.bin) для Switch | [![релиз](https://img.shields.io/github/v/release/Dimasick-git/Minecraft-Shader-Studio-for-Switch?style=flat-square&label=&color=c55a2b)](https://github.com/Dimasick-git/Minecraft-Shader-Studio-for-Switch/releases) |

### Порты игр

| Проект | Что это | Версия |
|---|---|:-:|
| [**ULTRAKILL NX**](https://github.com/Dimasick-git/ULTRAKILL-NX) | Неофициальный порт ULTRAKILL: гироскоп, FSR1, звук и видео | [![релиз](https://img.shields.io/github/v/release/Dimasick-git/ULTRAKILL-NX?style=flat-square&label=&color=c55a2b)](https://github.com/Dimasick-git/ULTRAKILL-NX/releases) |
| [**Lucid Blocks NX**](https://github.com/Dimasick-git/LUCID-BLOCKS-NX) | Неофициальный порт Lucid Blocks (Godot) | [![релиз](https://img.shields.io/github/v/release/Dimasick-git/LUCID-BLOCKS-NX?style=flat-square&label=&color=c55a2b)](https://github.com/Dimasick-git/LUCID-BLOCKS-NX/releases) |
| [**Vintage Story Android**](https://github.com/Dimasick-git/Vintage-Story-Android) | Неофициальный порт Vintage Story на Android ARM64 | [![релиз](https://img.shields.io/github/v/release/Dimasick-git/Vintage-Story-Android?style=flat-square&label=&color=c55a2b)](https://github.com/Dimasick-git/Vintage-Story-Android/releases) |

### Утилиты и сообщество

| Проект | Что это | Версия |
|---|---|:-:|
| [**Ryazhenka Updater**](https://github.com/Dimasick-git/AIO-Switch-Updater) | Обновление пакета Ряженки прямо на консоли (русский AIO Switch Updater) | [![релиз](https://img.shields.io/github/v/release/Dimasick-git/AIO-Switch-Updater?style=flat-square&label=&color=c55a2b)](https://github.com/Dimasick-git/AIO-Switch-Updater/releases) |
| [**Ryazhenkabestcfw Tuner**](https://github.com/Dimasick-git/Ryazhenkabestcfw-Tuner) | Пакет настроек и обслуживания для Atmosphère и меню Ryzhand | [![релиз](https://img.shields.io/github/v/release/Dimasick-git/Ryazhenkabestcfw-Tuner?style=flat-square&label=&color=c55a2b)](https://github.com/Dimasick-git/Ryazhenkabestcfw-Tuner/releases) |
| [**Ryazhenka-resore**](https://github.com/Dimasick-git/Ryazhenka-resore) | Зеркало ресурсов Ultra-NX/Ultra-Resources для тюнера, синк каждые 6 ч | [![релиз](https://img.shields.io/github/v/release/Dimasick-git/Ryazhenka-resore?style=flat-square&label=&color=c55a2b)](https://github.com/Dimasick-git/Ryazhenka-resore/releases) |
| [**RyazhaAI**](https://github.com/Dimasick-git/RyazhaAI) | Ассистент по CFW и homebrew на 12+ AI API | [![релиз](https://img.shields.io/github/v/release/Dimasick-git/RyazhaAI?style=flat-square&label=&color=c55a2b)](https://github.com/Dimasick-git/RyazhaAI/releases) |
| [**Ryazhenka Bot**](https://github.com/Dimasick-git/Ryazhenka_Bot) | Telegram-бот сообщества: поиск гайдов, автосинк YouTube и GitHub | [![обновлён](https://img.shields.io/github/last-commit/Dimasick-git/Ryazhenka_Bot?style=flat-square&label=&color=3e6b48)](https://github.com/Dimasick-git/Ryazhenka_Bot/commits) |
| [**Ryazha-cheker**](https://github.com/Dimasick-git/Ryazha-cheker) | Монитор репозиториев: коммиты, релизы, PR и прогоны — в Telegram | [![обновлён](https://img.shields.io/github/last-commit/Dimasick-git/Ryazha-cheker?style=flat-square&label=&color=3e6b48)](https://github.com/Dimasick-git/Ryazha-cheker/commits) |

### Исследования

| Проект | Что это | Версия |
|---|---|:-:|
| [**OLED refresh rate**](https://github.com/Dimasick-git/switch-oled-refresh-rate) | Что держит панель OLED выше ~64 Гц: замеры DSI | [![обновлён](https://img.shields.io/github/last-commit/Dimasick-git/switch-oled-refresh-rate?style=flat-square&label=&color=3e6b48)](https://github.com/Dimasick-git/switch-oled-refresh-rate/commits) |
| [**OLED panel lvl3**](https://github.com/Dimasick-git/switch-oled-panel-lvl3) | Снятие третьего уровня защиты регистров панели OLED (AMS699VC01) и карта её команд | [![обновлён](https://img.shields.io/github/last-commit/Dimasick-git/switch-oled-panel-lvl3?style=flat-square&label=&color=3e6b48)](https://github.com/Dimasick-git/switch-oled-panel-lvl3/commits) |

<!--/ECOSYSTEM-->

### Граф зависимостей

Направление стрелки: от компонента, который используется, к проекту-потребителю. Визуальная группа кодируется цветом узла.

<!--ECOSYSTEM-GRAPH-->

```mermaid
flowchart LR
  Ryzhenka(["Ryazhenka"]):::hub
  Atmosphere_RYZ["Atmosphere-RYZ"]:::g_cfw
  Hekate["hekate"]:::g_cfw
  Sys_clk["Ryazha-clk"]:::g_clk
  Ryazhahand_Overlay["Ryzhand Overlay"]:::g_overlays
  libryazhahand_deko["libryazhahand-deko"]:::g_overlays
  nx_ovlloader["nx-ovlloader"]:::g_overlays
  Ryazha_Status_Monitor["Ryazha Status Monitor"]:::g_overlays
  FPSLocker["FPSLocker"]:::g_overlays
  Fizeau["Fizeau"]:::g_overlays
  EdiZon["EdiZon"]:::g_overlays
  ovlSysmodules["ovlSysmodules"]:::g_overlays
  ReverseNX_RT["ReverseNX-RT"]:::g_overlays
  RyazhaTune["RyazhTune"]:::g_overlays
  Mission_Control["Mission Control"]:::g_sysmodules
  Switch_lite_Rumble["Switch Lite Rumble"]:::g_sysmodules
  PPSSPP["PPSSPP"]:::g_apps
  AIO_Switch_Updater["Ryazhenka Updater"]:::g_tools
  Ryazhenkabestcfw_Tuner["Ryazhenkabestcfw Tuner"]:::g_tools
  Ryazhenka_resore["Ryazhenka-resore"]:::g_tools
  Atmosphere_RYZ --> Ryzhenka
  Hekate --> Ryzhenka
  Ryazha_Status_Monitor --> Ryzhenka
  FPSLocker --> Ryzhenka
  Fizeau --> Ryzhenka
  EdiZon --> Ryzhenka
  ovlSysmodules --> Ryzhenka
  ReverseNX_RT --> Ryzhenka
  Mission_Control --> Ryzhenka
  PPSSPP --> Ryzhenka
  Ryazhenkabestcfw_Tuner --> Ryzhenka
  libryazhahand_deko --> Sys_clk
  libryazhahand_deko --> Ryazhahand_Overlay
  nx_ovlloader --> Ryazhahand_Overlay
  libryazhahand_deko --> Ryazha_Status_Monitor
  libryazhahand_deko --> FPSLocker
  libryazhahand_deko --> Fizeau
  libryazhahand_deko --> EdiZon
  libryazhahand_deko --> ovlSysmodules
  libryazhahand_deko --> ReverseNX_RT
  libryazhahand_deko --> RyazhaTune
  Atmosphere_RYZ --> Switch_lite_Rumble
  Ryazhahand_Overlay --> Switch_lite_Rumble
  RyazhaTune --> Switch_lite_Rumble
  Ryzhenka --> AIO_Switch_Updater
  Ryazhenka_resore --> Ryazhenkabestcfw_Tuner
  Ryazhahand_Overlay --> Ryazhenkabestcfw_Tuner
  classDef g_cfw fill:#c55a2b,stroke:#8f3d1b,color:#fff
  classDef g_clk fill:#a63d2f,stroke:#752a20,color:#fff
  classDef g_overlays fill:#3e6b48,stroke:#2a4a31,color:#fff
  classDef g_sysmodules fill:#2f6f73,stroke:#1f4d50,color:#fff
  classDef g_apps fill:#7a8b3b,stroke:#56622a,color:#fff
  classDef g_ports fill:#d9a441,stroke:#a87a25,color:#222
  classDef g_tools fill:#b07a45,stroke:#7d5530,color:#fff
  classDef g_research fill:#5f6b73,stroke:#424b51,color:#fff
  classDef hub fill:#e8d9b5,stroke:#c55a2b,stroke-width:3px,color:#3b2a1a
```

<!--/ECOSYSTEM-GRAPH-->

## Статистика

| Показатель | Значение |
|---|---:|
| Скачивания релизов проектов экосистемы | <!--TOTAL_DOWNLOADS-->**30093**<!--/TOTAL_DOWNLOADS--> |
| Публичные проекты в реестре | **<!--ECOSYSTEM-PROJECTS-->30<!--/ECOSYSTEM-PROJECTS-->** |
| Репозитории в счётчике загрузок | **<!--ECOSYSTEM-COUNT-->23<!--/ECOSYSTEM-COUNT-->** |
| Частота обновления счётчика | Каждые 6 часов через GitHub Actions |

<details>
<summary><strong>Методика подсчёта загрузок</strong></summary>

[`scripts/update_downloads.py`](scripts/update_downloads.py) суммирует загрузки файлов релизов репозиториев, перечисленных в [`scripts/repos.txt`](scripts/repos.txt). Список репозиториев и публичная таблица экосистемы строятся из [`scripts/ecosystem.json`](scripts/ecosystem.json). Проекты без релизных файлов не увеличивают счётчик.

</details>

## Документация

| Документ | Назначение |
|---|---|
| [INSTALL.md](docs/INSTALL.md) | Подготовка SD-карты, установка и первый запуск |
| [FAQ.md](docs/FAQ.md) | Совместимость, безопасность и типовые проблемы |
| [DEVELOPMENT.md](docs/DEVELOPMENT.md) | Локальная разработка, сборка и автоматизация |
| [CONTRIBUTING.md](docs/CONTRIBUTING.md) | Предложения изменений, issues и pull requests |
| [README-DEPLOY.md](README-DEPLOY.md) | Диагностика и публикация GitHub Pages |

## Поддержка и участие

- Релизы и история изменений: [GitHub Releases](https://github.com/Dimasick-git/Ryzhenka/releases).
- Вопросы и отчёты об ошибках: [Issues](https://github.com/Dimasick-git/Ryzhenka/issues). Укажите модель консоли, версии HOS и сборки, а также шаги для воспроизведения.
- Предложения по развитию: [руководство для участников](docs/CONTRIBUTING.md).
- Новости и обсуждения: [Telegram-сообщество](https://t.me/Ryazhenkacfw).

## English

Ryazhenka is a Nintendo Switch custom-firmware and homebrew ecosystem built around Atmosphère and hekate. The main release provides a configured CFW bundle; related public repositories add performance controls, overlays, system modules, applications, and research tools. The ecosystem catalog is generated from [`scripts/ecosystem.json`](scripts/ecosystem.json). The catalog does not imply that every listed project is included in every release: check the release notes for the exact contents and supported HOS/Atmosphère versions. Start with the [latest release](https://github.com/Dimasick-git/Ryzhenka/releases/latest) and follow the [installation guide](docs/INSTALL.md).

## Лицензия

Репозиторий распространяется по лицензии [MIT](LICENCE). Входящие в экосистему сторонние компоненты могут использовать другие лицензии; проверяйте условия соответствующих проектов.

<div align="center">

**Ryazhenka — Nintendo Switch CFW ecosystem**

</div>
