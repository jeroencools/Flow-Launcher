# Flow Launcher Themes & Plugins

A personal collection of custom themes and plugins for [Flow Launcher](https://www.flowlauncher.com/), the open source quick launcher for Windows.

The goal of this repository is to keep every theme and plugin self-contained, modular and easy to install or remove independently.

## Repository structure

```
Flow Launcher/
├── README.md
├── Themes/                 # Custom XAML themes, one file per theme
│   └── Mount Doom.xaml
└── Plugins/                # Custom plugins, one folder per plugin (planned)
    └── <PluginName>/
        ├── plugin.json     # Plugin metadata (ID, name, version, action keyword, entry point)
        ├── main.py         # Entry point (Python plugins)
        ├── requirements.txt
        └── Images/         # Plugin icon(s)
```

### Conventions

- **Themes** are single `.xaml` resource dictionaries that merge Flow Launcher's `Base.xaml` and only override the styles they need.
- **Plugins** each live in their own folder under `Plugins/` and follow the layout of the official [HelloWorldPython example plugin](https://github.com/Flow-Launcher/Flow.Launcher.Plugin.HelloWorldPython).
- Keep logic modular: separate query handling, actions and helpers into their own modules instead of one large script.
- Every theme and plugin should have a short header comment or description explaining its purpose.

## Themes

| Theme | Description | File |
|-------|-------------|------|
| Mount Doom | Dark volcanic theme: charred basalt backgrounds, molten lava accents and ember highlights. Orange query text, a glowing red caret and a flowing lava loading bar. | [`Themes/Mount Doom.xaml`](Themes/Mount%20Doom.xaml) |

### Installing a theme

1. Copy the `.xaml` file to `%APPDATA%\FlowLauncher\Themes\`.
2. Open Flow Launcher **Settings > Appearance**.
3. Select the theme from the theme list.

## Plugins

No plugins yet. New plugins will be added under `Plugins/` and listed here.

### Installing a plugin

1. Copy the plugin folder to `%APPDATA%\FlowLauncher\Plugins\`.
2. For Python plugins, install the dependencies into the plugin folder (see the plugin's own README), or make sure Python is configured in Flow Launcher **Settings > General > Python path**.
3. Restart Flow Launcher.

## Resources

- [Flow Launcher documentation](https://www.flowlauncher.com/docs/)
- [Flow Launcher on GitHub](https://github.com/Flow-Launcher/Flow.Launcher)
- [HelloWorldPython example plugin](https://github.com/Flow-Launcher/Flow.Launcher.Plugin.HelloWorldPython)
