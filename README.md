# Flow Launcher Themes & Plugins

A personal collection of custom themes and plugins for [Flow Launcher](https://www.flowlauncher.com/), the open source quick launcher for Windows.

The goal of this repository is to keep every theme and plugin self-contained, modular and easy to install or remove independently.

## Repository structure

```
Flow Launcher/
├── README.md
├── Themes/                 # Custom XAML themes, one file per theme
│   └── Mount Doom.xaml
└── Plugins/                # Custom plugins, one folder per plugin
    └── <PluginName>/
        ├── plugin.json     # Plugin metadata (ID, name, version, language, action keyword, entry point)
        ├── README.md       # Plugin-specific documentation
        ├── Images/         # Plugin icon(s)
        └── ...             # Source files, depending on the plugin language
```

### Supported plugin languages

Plugins are not limited to one language. Flow Launcher supports several plugin types; the `Language` and `ExecuteFileName` fields in `plugin.json` tell Flow Launcher how to run each plugin.

| Language | Typical entry point | Dependencies |
|----------|---------------------|--------------|
| C# / .NET | Compiled `.dll` | NuGet packages, bundled in the build output |
| Python | `main.py` | `requirements.txt`, installed into a `lib/` folder |
| JavaScript / TypeScript (Node.js) | `main.js` | `package.json` / `node_modules` |
| Executable | `.exe` (any language) | Bundled with the executable |

### Conventions

- **Themes** are single `.xaml` resource dictionaries that merge Flow Launcher's `Base.xaml` and only override the styles they need.
- **Plugins** each live in their own folder under `Plugins/`, with a `plugin.json` and their own README, regardless of language. Each plugin follows the conventions of the official example plugin for its language (for example [HelloWorldPython](https://github.com/Flow-Launcher/Flow.Launcher.Plugin.HelloWorldPython) for Python).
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

| Plugin | Language | Description | Folder |
|--------|----------|-------------|--------|
| Schoolvakanties Vlaanderen | Python | School holidays, school-free days and public holidays for Flemish education. Calculated offline from the official rules. Keyword: `vak`. | [`Plugins/SchoolHolidays`](Plugins/SchoolHolidays) |

### Installing a plugin

1. Build or prepare the plugin as described in its own README (for example `dotnet publish` for C#, `pip install -r requirements.txt -t lib` for Python, `npm install` for Node.js).
2. Copy the plugin folder (or its build output) to `%APPDATA%\FlowLauncher\Plugins\`.
3. For Python and Node.js plugins, make sure the runtime is available. Flow Launcher can download it automatically or use the path set in **Settings > General**.
4. Restart Flow Launcher.

## Resources

- [Flow Launcher documentation](https://www.flowlauncher.com/docs/)
- [Flow Launcher on GitHub](https://github.com/Flow-Launcher/Flow.Launcher)
- [HelloWorldPython example plugin](https://github.com/Flow-Launcher/Flow.Launcher.Plugin.HelloWorldPython)
- [Flow Launcher plugin development guide](https://www.flowlauncher.com/docs/#/develop-plugins)
