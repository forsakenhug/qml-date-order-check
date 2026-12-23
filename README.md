# QML Date Order Check

A dependency-free review check for QML screens that should follow the system's date order. It lists fixed day-first literals passed to `Qt.formatDate` or `Qt.locale().toString`, including simple conditional branches. For example, choosing between `dd/MM` and `dd/MM/yyyy` still forces day-first in both layouts.

```sh
python date_order_check.py shell/qml/Taskbar.qml settings/qml/pages/DateTimePage.qml
python -m unittest -v
```

Exit 0: no matching literals. Exit 1: review one or more reported locations. Exit 2: input error. A reported literal isn't always a bug: only use this check on surfaces meant to follow the locale. It does not rewrite files, parse arbitrary JavaScript, chase constants, or cover C++ and custom formatters. A locale-selected style such as `Locale.ShortFormat` avoids fixing the date order in the UI, but can change other details such as whether the year is shown; review those choices separately.

[Example report: Vela #451](https://github.com/vela-desktop/vela/issues/451). This is a standalone source check, not a patch or runtime test of Vela.

Read-only source check at Vela commit e7f3283b81e31d9ecd326de5a83a41a24def48f1:
four matching literals in Taskbar.qml (two), DateTimePage.qml and NotificationCenter.qml.
