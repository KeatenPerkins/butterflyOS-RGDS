# Tool artwork parity with the Flip

Reviewed the Flip's current tool metadata and custom PNG assets in
`bosFlip/butterflyOS/projects/ROCKNIX/packages/misc/modules/sources/`.
PortMaster is the sole matching RG DS Tools entry currently using an older stock
image. Its custom ship artwork is now packaged and installed live. The live
frontend's media API serves bytes identical to the Flip source PNG.

Reusable artwork for future tool ports:

- Blink, Bdex and Bslap: their corresponding tool icons.
- SD Card Info and Format 2nd SD Card: storage and formatting artwork.
- System Manager / Extended Diagnostics: system-manager artwork.
- Quick Start and Controls Guide: their matching guide artwork.

Reuse these assets when the corresponding tools are adapted to this device.
Miyoo preloader, boot-check and recovery tools/artwork are device-specific and
must not be copied into RG DS menus merely to match the Flip. Current stock
emulator launchers and RCLONE tools have no replacement custom PNG in the Flip
catalog; retain their artwork until replacements are provided.

Files uses the newly supplied RG DS `files.png`. App-name captions are dynamic
Tools-theme elements and are kept separate from all icons.
