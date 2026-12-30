# Files

Open **Tools → File Manager** on either RG DS model. The lower screen browses files;
the upper screen shows the selected item's path, size, modification time, free
space and operation status. Folder sizes are not scanned recursively.

Tap a folder to open it. Tap a file or hold an item for Actions. Drag the list to
scroll. With a controller, use the D-pad to select, A to open, B to go back and X
for Actions. Back at the Cards page asks before closing Files. The touch keyboard supports
new-folder names and renaming; a USB keyboard can type names too.

Copy or Move selects one item, including an entire folder. Browse to the
destination and choose Paste here. Existing names are preserved: a second copy
gets a suffix such as `game (2).sav`. Rename refuses an existing name. Moving or
renaming a game can break the association with its artwork, saves and settings;
those associated files are not renamed automatically.

**Move to Trash** asks for confirmation. Files remain in a hidden
`.butterflyos-trash` directory on their original card. **Actions → Restore last
delete** restores the most recent available item, keeping both if its original
name is already occupied. Trash uses card space; permanent deletion and a full
Trash browser are not part of this first version.

Copies run in a background worker with progress and cancellation. Files are
written under a temporary name and published without replacing existing files.
Cross-card moves retain the source until the copy completes, and retain both
copies if a source change is detected. Do not remove cards during file operations.
The browser limits access to the OS card, games library and mounted secondary SD
cards. Symbolic links and special files are not copied.

This first live version handles one selected item at a time. Archive extraction,
network servers, multiple selection and file previews are future work. The
existing terminal file manager remains the fallback on other devices.

Eight backend tests passed on the PC and on disposable SD-card fixtures. The
live two-screen layout was captured and inspected; controller and pen interaction
are ready for user qualification.
