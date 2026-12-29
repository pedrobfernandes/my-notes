# My Notes

🌍 Read this in other languages:

- 🇵🇹 Portuguese: [README.pt.md](README.pt.md)

**My Notes** is a desktop application for Linux, developed in Python and GTK 4, designed for creating and organizing notes and how-to guides.

The application allows you to write notes in Markdown, organize them using tags, mark them as favorites, search, preview formatted content and export notes to PDF.

The goal is to provide a simple, practical application that integrates naturally into the Linux desktop environment using GTK.

## Screenshots

### Main window

![Main window](screenshots/img-01-en.png)

### Editing a note

![Editing a note](screenshots/img-04-en.png)

### Managing tags

![Managing tags](screenshots/img-06-en.png)

### Dark theme

![Dark theme](screenshots/img-02-en.png)


## Features

- Create, edit and delete notes.
- Write notes using Markdown.
- Access GitHub's Markdown documentation directly from the note creation and editing windows.
- Switch between editing mode and preview mode.
- Light and dark themes — switch between themes in the note preview area, with the selected preference saved for future sessions.
- **Two-language support** — Interface available in Portuguese and English, with automatic language detection through the `LANG` environment variable.
- Organize notes using tags.
- Search notes by title.
- Filter notes by tags.
- Mark notes as favorites.
- Export notes to PDF.
- Create database backups.
- Restore notes and tags from backups.
- Delete all notes and tags.
- Automatic syntax highlighting for code blocks.
- Keyboard shortcuts for common operations.

## Technologies Used

- **Python 3** — programming language.
- **GTK 4** — graphical user interface.
- **PyGObject** — Python bindings for GTK.
- **WebKitGTK 6.0** — Markdown content rendering.
- **SQLite3** — notes and tags storage.
- **markdown-it-py** — Markdown-to-HTML conversion.
- **Highlight.js** — syntax highlighting for code blocks.

## Dependencies

Before installing the application, the following dependencies must be available on your system:

- Python 3.
- GTK 4.
- PyGObject — Python bindings for GTK 4.
- WebKitGTK 6.0.
- markdown-it-py.

Package names may vary depending on the Linux distribution you are using. Refer to your distribution's repositories and documentation to install the appropriate packages.

markdown-it-py is a Python dependency and can be installed using pip if it is not already available in the Python environment used by the application:

```bash
pip install markdown-it-py
```

On some Linux distributions, you may need to use the system Python environment or a virtual environment, depending on the distribution's package management policies.

The required Highlight.js files are already included in the project, along with their BSD 3-Clause license.

**Note:** The My Notes installer does not automatically check for or install dependencies. They must be installed before running the application.

## Installation

My Notes is designed to be installed in the user's home directory, without requiring administrator (`root`) privileges.

1. Download the project source code from GitHub.
2. Open a terminal and navigate to the `dist` directory:

```bash
cd my-notes/dist
```

3. Make the installer executable:

```bash
chmod +x install.sh
```

4. Run the installation:

```bash
./install.sh
```

The installer automatically sets up the required files and application shortcuts.

### File Locations

The application is installed in the following directories:

| Content | Location |
|---|---|
| Application files | `~/.local/share/my-notes-app/` |
| Data and database | `~/.local/share/my-notes/` |
| Launcher | `~/.local/bin/my-notes` |
| Uninstaller | `~/.local/bin/uninstall-my-notes` |
| Application shortcut | `~/.local/share/applications/` |
| Icon | `~/.local/share/icons/hicolor/256x256/apps/` |

After installation, My Notes is available in your desktop environment's application menu.

It can also be launched from the terminal:

```bash
my-notes
```

## Usage

The main interface provides access to the most common operations:

- **New:** creates a note.
- **Edit:** opens the selected note for editing.
- **Delete:** deletes the selected note.
- **Filter:** allows you to filter notes using tags.
- **More actions:** provides access to tag management, backup, restore and delete all notes.

### Markdown

Notes can be written using Markdown syntax.

The application provides a preview of the formatted content, including tables, lists, links, code blocks and other Markdown elements.

Code blocks include syntax highlighting and an option to copy their contents.

A help button is also available, opening GitHub's Markdown documentation in the system's default web browser.

### Favorites

Notes can be marked as favorites. Favorite notes appear at the top of the list, before all other notes.

### PDF Export

The selected note can be exported to PDF using the **Export PDF** option.

### Backup and Restore

The application allows you to create database backups in ZIP files.

During the restore process, a backup of the existing database is automatically created before the data is replaced.

## Data Storage

Notes and tags are stored locally in an SQLite database.

The data is stored in:

```text
~/.local/share/my-notes/
```

User data is independent of the application files.

This means that uninstalling My Notes does not delete existing notes or backups.

## Uninstallation

To uninstall My Notes, run the following command in the terminal:

```bash
uninstall-my-notes
```

The uninstaller removes the application files, shortcuts and icon.

**Notes and backups are preserved**, even after uninstallation.

If you install the application again, your existing data will still be available.

## Development

The source code is organized into Python modules, separating the graphical interface, note management, database, backups, Markdown rendering and other features.

This structure allows the application to be developed and improved modularly, without concentrating all the logic in a single file.

The `dist/` directory contains the files prepared for distribution and installation.

## Development Environment

My Notes was developed and tested on:

- MX Linux 25.3 (XFCE desktop environment).
- Python 3.13.5.
- GTK 4.18.6.
- PyGObject 3.50.0.
- WebKitGTK 6.0.

The application is intended for Linux environments with support for GTK 4 and WebKitGTK 6.0.
