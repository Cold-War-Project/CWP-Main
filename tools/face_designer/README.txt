LEADER FACE DESIGNER 1.0.1

Makes portrait DNA for Victoria 3 characters: shape a face from a photo or
with sliders, see it as the game draws it, and export it for a mod.

YOU NEED
  Your own copy of Victoria 3 on this computer. The app reads the game's
  heads, hair and colors from it and never changes anything in it. If it
  can't find the game it asks for the folder.

START
  Windows  Unzip the whole folder, then open "Leader Face Designer.exe".
           Windows may say it doesn't know the publisher, because the app
           isn't signed: choose More info, then Run anyway.
  Linux    Unpack the whole folder, then run ./leader-face-designer

USE
  1. Drop a photo on the window. The face takes its shape in a few seconds.
  2. Choose hair, beard, glasses and colors, and correct the sliders.
  3. Export. "Save file" writes a DNA file for your mod's common/dna_data
     folder. Then put the line  dna = <name>  in the character's template
     (common/character_templates). A woman's template also needs the line
     female = yes, or the game draws her as a man.
  Open lets you start from one of the game's historical characters, a DNA
  file, or DNA copied from somewhere else.

GOOD TO KNOW
  The preview shows the head only, without clothes, and the light in the
  game changes from screen to screen, so check important faces in the game.
  Photos stay on this computer. The app never goes online.

Made for the Cold War Project mod. It contains no Victoria 3 files. Not made
or endorsed by Paradox Interactive. Face detection: MediaPipe by Google
(Apache License 2.0, see licenses). Window: Electron (MIT license).
