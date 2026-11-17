# Save State Manager

The Flip's full-screen Save State Manager is ported to the RG DS Plus frontend.
It appears on the lower screen for games supported by the existing RetroArch
save-state integration. It does not replace DraStic's own state interface.

The header shows the game title and available cover/thumbnail artwork. Launch
choices use full-width rows: Start Game and, where applicable, Start Game Auto
Save. The three newest real states appear first, including the automatic state;
More Save States exposes older entries. States keep their screenshot, slot/time
and alternate-emulator information.

A selects or launches; B goes back. Existing Y Delete (with confirmation) and X
Copy to Free Slot actions remain. This UI port does not change M-button shortcuts,
state serialization, save directories or emulator launch policies. Menu touch is
still disabled during the separate touchscreen/emulator qualification.

## Development validation

Imported the implementation from the Flip's EmulationStation patches 055/056 and
combined it against the RGDS source into patch 100. Focused frontend build passed.
Deployed live while preserving the working Sway, controller and emulator setup.
Opened the manager for Pokemon Blue: cover, title, full-width launch rows and
No Save States Yet rendered correctly. Keyboard Back/reopen check completed with
no game process started and no frontend restarts.

Physical controls, creating/loading real states, ordering across more than three
states and copy/delete confirmation still require user regression testing. The
current test card had no states when the layout was checked.

Console navigation also uses a dedicated **Back** tile and `backArrow.png` artwork
in both ButterflyOS themes. The main Games home card retains its own artwork.
